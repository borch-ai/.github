#!/usr/bin/env python3
"""Shared org-wide PR review loop helper for AI agents (stdlib + `gh` CLI only).

Replaces timer-based polling with a single blocking call per review round:

    python3 scripts/pr_review.py wait          # block until Copilot reviewed HEAD and CI finished
    python3 scripts/pr_review.py threads       # print unresolved review threads as JSON
    python3 scripts/pr_review.py resolve FILE  # reply to + resolve threads listed in FILE ("-" = stdin)
    python3 scripts/pr_review.py ack --review-id ID --kind KIND --reason TEXT
    python3 scripts/pr_review.py rerequest     # request a fresh Copilot review on HEAD
    python3 scripts/pr_review.py gate          # Stop-hook entrypoint (reads hook JSON on stdin)
    python3 scripts/pr_review.py reset         # clear the review-loop marker

`wait` prints one JSON summary whose `status` is one of:
    clean           Copilot reviewed HEAD with zero unresolved threads and CI passed  -> loop done
    changes_needed  unresolved threads and/or failing CI                              -> fix, push, wait again
    copilot_failed  Copilot could not review (e.g. quota limit)                       -> hand off to a human
    timeout         Copilot review or CI did not finish in time                       -> re-wait (up to 2 consecutive timeouts)
    round_limit     changes still needed after the final allowed round                -> hand off to a human

Loop state lives in a marker file inside the repo's git dir (never committed), or under
`~/.cache/borch-ai/review-loop/` when targeting an external `--repo` outside the local checkout.
The Stop hook (`gate`) only blocks normal completion (`NO_TOOL_CALL`) while that marker is `active`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

DEFAULT_MAX_ROUNDS = 4
DEFAULT_TIMEOUT_S = 1800
DEFAULT_INTERVAL_S = 20
MAX_GATE_BLOCKS = 3
MAX_CONSECUTIVE_TIMEOUTS = 2
MARKER_NAME = "borch-review-loop.json"
ACK_KINDS = frozenset({"body_findings", "changes_requested"})
COPILOT_REVIEWER_LOGIN = "copilot-pull-request-reviewer[bot]"
# Exact account names Copilot code review posts as (REST bot login, GraphQL login, timeline actor).
COPILOT_LOGINS = frozenset(
    {COPILOT_REVIEWER_LOGIN, "copilot-pull-request-reviewer", "copilot"}
)
# A real failure notice is a short plain message that *starts* with this phrase; a completed review
# (which may quote the phrase while discussing code) always carries the ccr-overview marker.
COPILOT_FAILURE_RE = re.compile(r"\A\s*Copilot was unable to review", re.IGNORECASE)
COPILOT_OVERVIEW_MARKER = "ccr-overview"
# Findings Copilot reports only in the review body (not as inline threads) live under a collapsible
# section heading such as `<summary><strong>Previously missed (2)</strong></summary>`.
BODY_FINDINGS_RE = re.compile(
    r"(?:<summary>|<strong>|\*\*)\s*(?:<strong>\s*)?Previously missed\s*\((\d+)\)",
    re.IGNORECASE,
)
REPO_SLUG_RE = re.compile(r"\A[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")

TERMINAL_STATUSES = frozenset({"clean", "copilot_failed", "round_limit"})
# Only block normal turn completion; never fight user cancellations, errors, or budget limits.
BLOCKABLE_TERMINATION_REASONS = frozenset({"", "NO_TOOL_CALL"})
INACTIVE_REVIEW_STATES = frozenset({"PENDING", "DISMISSED"})
FORMAL_DECISION_STATES = frozenset({"APPROVED", "CHANGES_REQUESTED"})


class GhError(RuntimeError):
    """Raised when a `gh` invocation fails."""


# --------------------------------------------------------------------------------------------------
# gh / git plumbing
# --------------------------------------------------------------------------------------------------


def validate_repo_slug(slug: str) -> str:
    """Validate and normalize an `owner/repo` slug."""
    cleaned = slug.strip()
    if not REPO_SLUG_RE.match(cleaned) or ".." in cleaned.split("/"):
        raise ValueError(f"invalid repository slug {slug!r}; expected 'owner/repo'")
    return cleaned


def run_gh(
    args: list[str], *, check: bool = True, cwd: Path | None = None
) -> str:
    """Run `gh` with the given arguments and return stdout."""
    proc = subprocess.run(
        ["gh", *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=str(cwd) if cwd is not None else None,
    )
    if check and proc.returncode != 0:
        raise GhError(
            f"gh {' '.join(args)} failed ({proc.returncode}): {proc.stderr.strip()}"
        )
    return proc.stdout


def gh_json(
    args: list[str], *, check: bool = True, cwd: Path | None = None
) -> Any:
    out = run_gh(args, check=check, cwd=cwd).strip()
    return json.loads(out) if out else None


def git_dir(cwd: Path | None = None) -> Path | None:
    """Return the absolute `.git` directory for `cwd` (or current directory), or None if not a git repo."""
    cmd = ["git"]
    if cwd is not None:
        cmd.extend(["-C", str(cwd)])
    cmd.extend(["rev-parse", "--absolute-git-dir"])
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    return Path(proc.stdout.strip())


def marker_path(
    *,
    slug: str | None = None,
    explicit_repo: bool = False,
    repo_dir: Path | None = None,
) -> Path:
    """Resolve the marker file path for the review loop.

    Priority:
    1. `BORCH_PR_MARKER` environment variable override.
    2. When targeting an explicit `--repo` (to avoid clobbering the local checkout's Stop-hook
       marker) or when outside a git repo: `~/.cache/borch-ai/review-loop/<owner>__<repo>.json`.
    3. Inside a local git checkout: `<git-dir>/borch-review-loop.json`.
    """
    override = os.environ.get("BORCH_PR_MARKER")
    if override:
        return Path(override)
    if not explicit_repo:
        gdir = git_dir(cwd=repo_dir)
        if gdir is not None:
            return gdir / MARKER_NAME
    cache_root = Path.home() / ".cache" / "borch-ai" / "review-loop"
    if slug:
        safe = validate_repo_slug(slug).replace("/", "__")
        return cache_root / f"{safe}.json"
    return cache_root / MARKER_NAME


def repo_slug(repo: str | None = None, *, cwd: Path | None = None) -> str:
    if repo:
        return validate_repo_slug(repo)
    return validate_repo_slug(
        gh_json(["repo", "view", "--json", "nameWithOwner"], cwd=cwd)["nameWithOwner"]
    )


def current_pr_number(
    slug: str | None = None, *, cwd: Path | None = None
) -> int:
    args = ["pr", "view", "--json", "number"]
    if slug:
        args.extend(["-R", slug])
    return int(gh_json(args, cwd=cwd)["number"])


def head_sha(slug: str, pr: int, *, cwd: Path | None = None) -> str:
    return gh_json(
        ["pr", "view", str(pr), "-R", slug, "--json", "headRefOid"], cwd=cwd
    )["headRefOid"]


def fetch_reviews(
    slug: str, pr: int, *, cwd: Path | None = None
) -> list[dict[str, Any]]:
    pages = gh_json(
        ["api", "--paginate", "--slurp", f"repos/{slug}/pulls/{pr}/reviews?per_page=100"],
        cwd=cwd,
    )
    return [review for page in pages or [] for review in page]


def fetch_checks(
    slug: str, pr: int, *, cwd: Path | None = None
) -> list[dict[str, Any]]:
    # `gh pr checks` exits non-zero while checks are pending or failing; the JSON is still valid.
    return (
        gh_json(
            ["pr", "checks", str(pr), "-R", slug, "--json", "name,bucket,link"],
            check=False,
            cwd=cwd,
        )
        or []
    )


THREADS_QUERY = """
query($owner: String!, $name: String!, $pr: Int!, $endCursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequest(number: $pr) {
      reviewThreads(first: 100, after: $endCursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          isResolved
          isOutdated
          comments(first: 1) { nodes { databaseId path line body author { login } } }
        }
      }
    }
  }
}
"""

RESOLVE_MUTATION = """
mutation($threadId: ID!) {
  resolveReviewThread(input: {threadId: $threadId}) { thread { id isResolved } }
}
"""


@dataclass
class Thread:
    thread_id: str
    comment_id: int | None
    path: str | None
    line: int | None
    author: str | None
    outdated: bool
    body: str


def fetch_unresolved_threads(
    slug: str, pr: int, *, cwd: Path | None = None
) -> list[Thread]:
    owner, name = validate_repo_slug(slug).split("/", 1)
    pages = gh_json(
        [
            "api",
            "graphql",
            "--paginate",
            "--slurp",
            "-f",
            f"query={THREADS_QUERY}",
            "-f",
            f"owner={owner}",
            "-f",
            f"name={name}",
            "-F",
            f"pr={pr}",
        ],
        cwd=cwd,
    )
    return parse_threads(pages)


def parse_threads(pages: dict[str, Any] | list[dict[str, Any]]) -> list[Thread]:
    """Parse one GraphQL response or a list of paginated responses into unresolved threads."""
    if isinstance(pages, dict):
        pages = [pages]
    nodes = [
        node
        for page in pages
        for node in page["data"]["repository"]["pullRequest"]["reviewThreads"]["nodes"]
    ]
    threads = []
    for node in nodes:
        if node.get("isResolved"):
            continue
        first = (node.get("comments", {}).get("nodes") or [{}])[0]
        threads.append(
            Thread(
                thread_id=node["id"],
                comment_id=first.get("databaseId"),
                path=first.get("path"),
                line=first.get("line"),
                author=(first.get("author") or {}).get("login"),
                outdated=bool(node.get("isOutdated")),
                body=first.get("body", ""),
            )
        )
    return threads


# --------------------------------------------------------------------------------------------------
# Pure decision logic (unit-tested)
# --------------------------------------------------------------------------------------------------


def submitted_copilot_reviews(reviews: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return all submitted (non-pending) Copilot reviews across all commits, including dismissals."""
    return [
        r
        for r in reviews
        if (r.get("user") or {}).get("login", "").lower() in COPILOT_LOGINS
        and (r.get("state") or "").strip().upper() != "PENDING"
    ]


def active_copilot_reviews(
    reviews: list[dict[str, Any]],
    head: str,
    *,
    after_review_id: int | None = None,
) -> list[dict[str, Any]]:
    """Return all active (non-pending, non-dismissed) Copilot reviews on the given HEAD commit.

    When `after_review_id` is given (e.g. after `rerequest` on the same HEAD), only reviews
    submitted strictly after that review are returned.
    """
    on_head = [
        r
        for r in submitted_copilot_reviews(reviews)
        if r.get("commit_id") == head
        and (r.get("state") or "").strip().upper() not in INACTIVE_REVIEW_STATES
    ]
    if after_review_id is None:
        return on_head
    for idx, rev in enumerate(on_head):
        if rev.get("id") == after_review_id:
            return on_head[idx + 1 :]
    return [
        r
        for r in on_head
        if isinstance(r.get("id"), int) and r["id"] > after_review_id
    ]


def latest_submitted_copilot_review(
    reviews: list[dict[str, Any]], head: str
) -> dict[str, Any] | None:
    """Return Copilot's most recent submitted review on HEAD, including `DISMISSED` reviews."""
    on_head = [r for r in submitted_copilot_reviews(reviews) if r.get("commit_id") == head]
    return on_head[-1] if on_head else None


def latest_copilot_review(
    reviews: list[dict[str, Any]],
    head: str,
    *,
    after_review_id: int | None = None,
) -> dict[str, Any] | None:
    """Return Copilot's most recent active review of the given HEAD commit, if any."""
    on_head = active_copilot_reviews(reviews, head, after_review_id=after_review_id)
    return on_head[-1] if on_head else None


def effective_copilot_decision(
    reviews: list[dict[str, Any]], head: str
) -> dict[str, Any] | None:
    """Return Copilot's effective formal decision review (`APPROVED` / `CHANGES_REQUESTED`).

    In GitHub's review model:
    - A subsequent `COMMENTED` review does not revoke an earlier formal decision.
    - A `DISMISSED` review acts as a reset boundary and never revives an earlier decision.
    - `CHANGES_REQUESTED` remains effective across pushes until superseded by `APPROVED` or
      dismissed.
    - `APPROVED` only applies when it targets the current HEAD commit.
    Falls back to the latest non-formal active review on HEAD when no effective formal decision
    applies (never reviving an older formal decision on HEAD).
    """
    decision: dict[str, Any] | None = None
    for r in submitted_copilot_reviews(reviews):
        state = (r.get("state") or "").strip().upper()
        if state in FORMAL_DECISION_STATES:
            decision = r
        elif state == "DISMISSED":
            decision = None

    if decision is not None:
        state = (decision.get("state") or "").strip().upper()
        if state == "CHANGES_REQUESTED" or decision.get("commit_id") == head:
            return decision

    latest = latest_copilot_review(reviews, head)
    if (
        latest is not None
        and (latest.get("state") or "").strip().upper() in FORMAL_DECISION_STATES
    ):
        return None
    return latest


def copilot_approval_state(review: dict[str, Any] | None) -> tuple[str | None, bool]:
    """Return `(review_state, approved)` from a GitHub review payload."""
    if not review:
        return None, False
    state = (review.get("state") or "").strip().upper() or None
    return state, state == "APPROVED"


def is_failure_notice(body: str) -> bool:
    return COPILOT_OVERVIEW_MARKER not in body and bool(COPILOT_FAILURE_RE.search(body))


def has_body_findings(body: str) -> bool:
    """True if a completed review has a non-empty 'Previously missed (N)' findings section."""
    return any(int(m.group(1)) > 0 for m in BODY_FINDINGS_RE.finditer(body))


class _TextExtractor(HTMLParser):
    """Collect text content from review HTML; literal `<` in prose (e.g. `< 0`) stays as text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def review_text(body: str) -> str:
    """Strip HTML from a review body so the agent can read every body-level finding (untruncated)."""
    parser = _TextExtractor()
    parser.feed(body)
    parser.close()
    text = "".join(parser.parts)
    return "\n".join(line.rstrip() for line in text.splitlines() if line.strip())


def copilot_review_state(
    reviews: list[dict[str, Any]],
    head: str,
    *,
    after_review_id: int | None = None,
) -> str:
    """Return 'reviewed', 'failed', or 'pending' for Copilot's review of the given HEAD commit."""
    latest = latest_copilot_review(reviews, head, after_review_id=after_review_id)
    if latest is None:
        return "pending"
    if is_failure_notice(latest.get("body") or ""):
        return "failed"
    return "reviewed"


def ci_state(checks: list[dict[str, Any]]) -> str:
    """Collapse `gh pr checks` buckets into 'pending', 'failed', or 'passed'."""
    if not checks:
        return "pending"  # checks are not registered yet right after a push
    buckets = {c.get("bucket") for c in checks}
    if "pending" in buckets:
        return "pending"
    if buckets & {"fail", "cancel"}:
        return "failed"
    return "passed"


def classify(
    copilot: str,
    ci: str,
    threads: list[Thread],
    *,
    timed_out: bool,
    round_num: int,
    max_rounds: int,
    body_findings: bool = False,
    changes_requested: bool = False,
) -> str:
    if copilot == "failed":
        return "copilot_failed"
    if timed_out:
        return "timeout"
    if round_num > max_rounds:
        return "round_limit"
    if not threads and not body_findings and not changes_requested and ci == "passed":
        return "clean"
    if round_num >= max_rounds:
        return "round_limit"
    return "changes_needed"


def next_round(marker: dict[str, Any] | None, pr: int, head: str) -> int:
    """Compute the round number for `(pr, head)`.

    - A new PR starts at round 1.
    - A new HEAD on the same PR increments the round.
    - A `rerequest` on the same HEAD (marked with `rerequest_pending_round: True`) increments
      the round once so re-requested rounds count toward the round cap.
    - Re-waiting on the same HEAD (after a timeout or `ack`) keeps the current round.
    """
    if not marker or marker.get("pr") != pr:
        return 1
    prev = int(marker.get("round", 0))
    if marker.get("head") != head:
        return prev + 1
    if marker.get("rerequest_pending_round"):
        return prev + 1
    return max(prev, 1)


def is_acknowledged(
    marker: dict[str, Any] | None,
    pr: int,
    head: str,
    review_id: Any,
    *,
    kind: str = "body_findings",
) -> bool:
    """True if the given kind (`body_findings` or `changes_requested`) was acked on review/HEAD."""
    if not marker or marker.get("pr") != pr or review_id is None:
        return False
    return any(
        a.get("head") == head
        and a.get("review_id") == review_id
        and a.get("kind", "body_findings") == kind
        for a in marker.get("acked_reviews", [])
    )


def acknowledge(
    marker: dict[str, Any] | None,
    pr: int,
    review_id: int,
    reason: str,
    *,
    kind: str = "body_findings",
) -> dict[str, Any]:
    """Record that body findings or a threadless change request on the waited review were handled.

    Acknowledgements are scoped per `(review_id, kind, HEAD)` so acknowledging a change-request
    decision never silences independent body findings (or vice versa), and only review IDs from
    the most recent `wait` can be acknowledged.
    """
    if kind not in ACK_KINDS:
        raise ValueError(
            f"invalid ack kind {kind!r}; expected one of {sorted(ACK_KINDS)}"
        )
    if not marker or marker.get("pr") != pr:
        raise ValueError(f"no review-loop marker for PR #{pr}; run `wait` first")
    candidate_ids = (
        (marker.get("decision_review_id"),)
        if kind == "changes_requested"
        else (marker.get("review_id"), marker.get("decision_review_id"))
    )
    valid_ids = {rid for rid in candidate_ids if rid is not None}
    if review_id not in valid_ids:
        raise ValueError(
            f"review {review_id} is not a valid {kind} review for the latest wait "
            f"({sorted(valid_ids)} on {marker.get('head')}); run `wait` again"
        )
    if not reason.strip():
        raise ValueError("an acknowledgement requires a reason")
    acked = [
        a
        for a in marker.get("acked_reviews", [])
        if not (a.get("review_id") == review_id and a.get("kind", "body_findings") == kind)
    ] + [
        {
            "review_id": review_id,
            "kind": kind,
            "head": marker.get("head"),
            "reason": reason.strip(),
        }
    ]
    return {**marker, "acked_reviews": acked}


def gate_decision(
    hook_input: dict[str, Any], marker: dict[str, Any] | None, *, disabled: bool
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Decide whether the Stop hook should block. Returns (hook_output, updated_marker_or_None)."""
    allow = {"decision": "allow"}
    if disabled or not marker or marker.get("state") != "active":
        return allow, None
    term_reason = hook_input.get("terminationReason") or ""
    if term_reason not in BLOCKABLE_TERMINATION_REASONS:
        return allow, None  # never fight user cancellation, errors, or budget/invocation caps
    if hook_input.get("fullyIdle") is False:
        return allow, None  # a background `wait` is still running and will wake the agent
    blocks = int(marker.get("gate_blocks", 0))
    if blocks >= MAX_GATE_BLOCKS:
        return allow, None  # escape hatch: never trap the agent indefinitely
    updated = {**marker, "gate_blocks": blocks + 1}
    if marker.get("status") == "timeout":
        next_action = (
            "Last wait timed out while Copilot or CI was still pending; start `task pr-wait` "
            "(or `pr_review.py wait`) in the background again on the same HEAD "
            "(re-waiting does not increment the round count)."
        )
    else:
        next_action = (
            "Address unresolved threads / failing CI, run local verification (`task all` or "
            "`make all`), push (or run `pr-rerequest` for no-code rounds), reply to and resolve "
            "threads (`task pr-resolve`), then start `task pr-wait` in the background."
        )
    reason = (
        f"PR review loop is still active for PR #{marker.get('pr')} "
        f"(round {marker.get('round')}/{marker.get('max_rounds')}, last status: {marker.get('status')}). "
        f"{next_action} "
        "If pausing to replan or hand off to the human, run `task pr-loop-reset` "
        "(or `pr_review.py reset`) and explain why."
    )
    return {"decision": "continue", "reason": reason}, updated


# --------------------------------------------------------------------------------------------------
# Marker persistence
# --------------------------------------------------------------------------------------------------


def read_marker(path: Path) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def write_marker(path: Path, marker: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(marker, indent=2) + "\n")


# --------------------------------------------------------------------------------------------------
# Commands
# --------------------------------------------------------------------------------------------------


def wait_for_review(
    pr: int,
    *,
    slug: str,
    timeout_s: int = DEFAULT_TIMEOUT_S,
    interval_s: int = DEFAULT_INTERVAL_S,
    max_rounds: int = DEFAULT_MAX_ROUNDS,
    marker_file: Path | None = None,
    after_review_id: int | None = None,
    cwd: Path | None = None,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    if max_rounds < 1:
        raise ValueError(f"max_rounds must be >= 1, got {max_rounds}")
    marker_file = marker_file or marker_path(slug=slug, repo_dir=cwd)
    start = clock()
    start_marker = read_marker(marker_file)
    same_pr_start = bool(start_marker) and start_marker.get("pr") == pr
    marker_after_id = (
        start_marker.get("wait_after_review_id")
        if same_pr_start and start_marker is not None
        else None
    )
    marker_after_head = (
        start_marker.get("wait_after_head")
        if same_pr_start and start_marker is not None
        else None
    )
    head = ""
    copilot, ci, timed_out = "pending", "pending", False
    checks: list[dict[str, Any]] = []
    reviews: list[dict[str, Any]] = []
    effective_after_id: int | None = None

    while True:
        head = head_sha(slug, pr, cwd=cwd)
        if after_review_id is not None:
            effective_after_id = after_review_id
        elif marker_after_id is not None and marker_after_head == head:
            effective_after_id = marker_after_id
        else:
            effective_after_id = None

        reviews = fetch_reviews(slug, pr, cwd=cwd)
        copilot = copilot_review_state(reviews, head, after_review_id=effective_after_id)
        checks = fetch_checks(slug, pr, cwd=cwd)
        ci = ci_state(checks)
        done = copilot == "failed" or (copilot == "reviewed" and ci != "pending")
        if not done:
            if clock() - start >= timeout_s:
                timed_out = True
            else:
                sleep(interval_s)
                continue
        threads = fetch_unresolved_threads(slug, pr, cwd=cwd)
        if not timed_out and head_sha(slug, pr, cwd=cwd) != head:
            continue  # a push landed while collecting: never report a stale HEAD as clean
        break

    latest = latest_copilot_review(
        reviews, head, after_review_id=None if timed_out else effective_after_id
    )
    decision = effective_copilot_decision(reviews, head)
    body = (latest or {}).get("body") or ""
    decision_body = (decision or {}).get("body") or ""
    review_id = (latest or {}).get("id")
    decision_review_id = (decision or {}).get("id")
    review_state, raw_approved = copilot_approval_state(decision)
    copilot_approved = raw_approved and (decision or {}).get("commit_id") == head
    latest_body_findings = copilot == "reviewed" and has_body_findings(body)
    decision_body_findings = (
        decision is not None
        and not is_failure_notice(decision_body)
        and has_body_findings(decision_body)
    )
    raw_changes_requested = review_state == "CHANGES_REQUESTED"
    latest_body_unacked = latest_body_findings and not is_acknowledged(
        start_marker, pr, head, review_id, kind="body_findings"
    )
    decision_body_unacked = decision_body_findings and not is_acknowledged(
        start_marker, pr, head, decision_review_id, kind="body_findings"
    )
    changes_req_acked = raw_changes_requested and is_acknowledged(
        start_marker, pr, head, decision_review_id, kind="changes_requested"
    )
    body_findings = latest_body_unacked or decision_body_unacked
    body_acked = (latest_body_findings or decision_body_findings) and not body_findings
    changes_requested = raw_changes_requested and not changes_req_acked
    round_num = next_round(start_marker, pr, head)
    status = classify(
        copilot,
        ci,
        threads,
        timed_out=timed_out,
        round_num=round_num,
        max_rounds=max_rounds,
        body_findings=body_findings,
        changes_requested=changes_requested,
    )
    same_head = same_pr_start and start_marker is not None and start_marker.get("head") == head
    same_round_retry = same_head and not (
        start_marker is not None and start_marker.get("rerequest_pending_round")
    )
    prev_timeouts = (
        int(start_marker.get("consecutive_timeouts", 0))
        if same_round_retry and start_marker is not None
        else 0
    )
    consecutive_timeouts = prev_timeouts + 1 if status == "timeout" else 0
    is_terminal = status in TERMINAL_STATUSES or (
        status == "timeout" and consecutive_timeouts >= MAX_CONSECUTIVE_TIMEOUTS
    )
    summary = {
        "status": status,
        "repo": slug,
        "pr": pr,
        "head": head,
        "round": round_num,
        "max_rounds": max_rounds,
        "consecutive_timeouts": consecutive_timeouts,
        "copilot": copilot,
        "copilot_review_state": review_state,
        "copilot_approved": copilot_approved,
        "changes_requested": changes_requested,
        "changes_requested_acked": changes_req_acked,
        "ci": ci,
        "failing_checks": [
            {"name": c.get("name"), "link": c.get("link")}
            for c in checks
            if c.get("bucket") in {"fail", "cancel"}
        ],
        "unresolved_threads": [asdict(t) for t in threads],
        "body_findings": body_findings,
        "body_findings_acked": body_acked,
        "review_id": review_id,
        "decision_review_id": decision_review_id,
        "copilot_review": review_text(body),
        "decision_review": review_text(decision_body),
        "elapsed_s": round(clock() - start),
    }
    write_marker(
        marker_file,
        {
            "repo": slug,
            "pr": pr,
            "head": head,
            "review_id": review_id,
            "decision_review_id": decision_review_id,
            "wait_after_review_id": effective_after_id if timed_out else None,
            "wait_after_head": head if timed_out and effective_after_id is not None else None,
            "rerequest_pending_round": False,
            "round": round_num,
            "max_rounds": max_rounds,
            "status": status,
            "consecutive_timeouts": consecutive_timeouts,
            "state": "done" if is_terminal else "active",
            "gate_blocks": 0,
            "acked_reviews": (start_marker or {}).get("acked_reviews", [])
            if same_pr_start
            else [],
            "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        },
    )
    return summary


def rerequest_copilot_review(
    slug: str,
    pr: int,
    *,
    marker_file: Path | None = None,
    max_rounds: int = DEFAULT_MAX_ROUNDS,
    cwd: Path | None = None,
) -> dict[str, Any]:
    """Request a fresh Copilot review on the PR's current HEAD and arm the marker for `wait`.

    Records the latest submitted Copilot review ID on HEAD (including dismissed reviews) so the
    next `wait` blocks until a new review arrives and counts toward the round cap. Refuses to
    issue a new request once the PR's review loop has exhausted its round cap or hit a terminal
    `copilot_failed` / `round_limit` state.
    """
    if max_rounds < 1:
        raise ValueError(f"max_rounds must be >= 1, got {max_rounds}")
    slug = validate_repo_slug(slug)
    marker_file = marker_file or marker_path(slug=slug, repo_dir=cwd)
    existing = read_marker(marker_file)
    same_pr = bool(existing) and existing.get("pr") == pr
    prev_round = int(existing.get("round", 0)) if same_pr and existing is not None else 0
    prev_max = (
        int(existing.get("max_rounds", max_rounds))
        if same_pr and existing is not None
        else max_rounds
    )
    effective_max = min(max_rounds, prev_max)
    if same_pr and existing is not None:
        prev_status = existing.get("status")
        if prev_status in {"round_limit", "copilot_failed"}:
            raise ValueError(
                f"PR #{pr} is already in terminal state {prev_status!r} "
                f"(round {prev_round}/{effective_max}); hand off to a human or reset the marker"
            )
        if prev_round >= effective_max:
            raise ValueError(
                f"PR #{pr} already reached the round cap ({prev_round}/{effective_max}); "
                "refusing to request another review round"
            )

    head = head_sha(slug, pr, cwd=cwd)
    reviews = fetch_reviews(slug, pr, cwd=cwd)
    latest = latest_submitted_copilot_review(reviews, head)
    after_review_id = (latest or {}).get("id")

    run_gh(
        [
            "api",
            "-X",
            "POST",
            f"repos/{slug}/pulls/{pr}/requested_reviewers",
            "-f",
            f"reviewers[]={COPILOT_REVIEWER_LOGIN}",
        ],
        cwd=cwd,
    )

    head_changed = same_pr and existing is not None and existing.get("head") != head
    write_marker(
        marker_file,
        {
            "repo": slug,
            "pr": pr,
            "head": head,
            "review_id": after_review_id,
            "decision_review_id": (existing or {}).get("decision_review_id") if same_pr else None,
            "wait_after_review_id": after_review_id,
            "wait_after_head": head if after_review_id is not None else None,
            "rerequest_pending_round": same_pr and (after_review_id is not None or head_changed),
            "round": prev_round,
            "max_rounds": effective_max,
            "status": "rerequested",
            "consecutive_timeouts": 0,
            "state": "active",
            "gate_blocks": 0,
            "acked_reviews": (existing or {}).get("acked_reviews", []) if same_pr else [],
            "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        },
    )
    return {
        "rerequested": True,
        "repo": slug,
        "pr": pr,
        "head": head,
        "reviewer": COPILOT_REVIEWER_LOGIN,
        "wait_after_review_id": after_review_id,
    }


def resolve_threads(
    slug: str,
    pr: int,
    items: list[dict[str, Any]],
    *,
    cwd: Path | None = None,
) -> list[dict[str, Any]]:
    """Reply to each thread's first comment (if a reply is given) and resolve the thread.

    All items are validated before any API call, so a malformed file never resolves a thread
    whose reply could not be posted.
    """
    slug = validate_repo_slug(slug)
    for item in items:
        if not item.get("thread_id"):
            raise ValueError(f"missing thread_id: {item!r}")
        if item.get("reply") and not item.get("comment_id"):
            raise ValueError(
                f"thread {item['thread_id']}: a reply requires comment_id (no threads were resolved)"
            )

    results = []
    for item in items:
        thread_id = item["thread_id"]
        reply = item.get("reply")
        comment_id = item.get("comment_id")
        if reply:
            run_gh(
                [
                    "api",
                    "-X",
                    "POST",
                    f"repos/{slug}/pulls/{pr}/comments/{comment_id}/replies",
                    "-f",
                    f"body={reply}",
                ],
                cwd=cwd,
            )
        data = gh_json(
            [
                "api",
                "graphql",
                "-f",
                f"query={RESOLVE_MUTATION}",
                "-f",
                f"threadId={thread_id}",
            ],
            cwd=cwd,
        )
        resolved = data["data"]["resolveReviewThread"]["thread"]["isResolved"]
        results.append({"thread_id": thread_id, "replied": bool(reply), "resolved": resolved})
    return results


def _env_flag_off(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"off", "0", "false", "no"}


def cmd_gate(stdin_text: str) -> str:
    """Stop-hook entrypoint. Must never raise: any error allows the stop."""
    try:
        hook_input = json.loads(stdin_text) if stdin_text.strip() else {}
        path = marker_path()
        output, updated = gate_decision(
            hook_input, read_marker(path), disabled=_env_flag_off("BORCH_PR_GATE")
        )
        if updated is not None:
            write_marker(path, updated)
        return json.dumps(output)
    except Exception as exc:  # a broken gate must never trap the agent
        return json.dumps({"decision": "allow", "reason": f"pr gate error: {exc}"})


def cmd_ack(
    pr: int,
    review_id: int,
    reason: str,
    *,
    kind: str = "body_findings",
    marker_file: Path | None = None,
) -> int:
    """Acknowledge handled body findings or threadless change requests; next `wait` on HEAD can then be clean."""
    path = marker_file or marker_path()
    try:
        updated = acknowledge(read_marker(path), pr, review_id, reason, kind=kind)
    except ValueError as exc:
        print(json.dumps({"acked": False, "error": str(exc)}))
        return 1
    write_marker(path, updated)
    print(
        json.dumps(
            {
                "acked": True,
                "pr": pr,
                "review_id": review_id,
                "kind": kind,
                "head": updated.get("head"),
            }
        )
    )
    return 0


def _add_repo_args(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--repo",
        help="GitHub repository slug `owner/repo` (default: detected via `gh repo view`)",
    )
    p.add_argument(
        "--dir",
        dest="repo_dir",
        type=Path,
        help="Working directory of the local git clone (default: current directory)",
    )


def _default_max_rounds() -> int:
    raw = os.environ.get("BORCH_PR_MAX_ROUNDS", "").strip()
    if not raw:
        return DEFAULT_MAX_ROUNDS
    val = int(raw)
    if val < 1:
        raise ValueError(f"BORCH_PR_MAX_ROUNDS must be >= 1, got {raw!r}")
    return val


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["gate"]:
        # Fail-open fast path: nothing (env parsing, argparse) may stand between the hook and JSON.
        print(cmd_gate(sys.stdin.read()))
        return 0

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p_wait = sub.add_parser("wait", help="Block until Copilot reviewed HEAD and CI finished")
    _add_repo_args(p_wait)
    p_wait.add_argument("--pr", type=int, help="PR number (default: PR for current branch)")
    p_wait.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_S)
    p_wait.add_argument("--interval", type=int, default=DEFAULT_INTERVAL_S)
    p_wait.add_argument("--max-rounds", type=int, default=_default_max_rounds())
    p_wait.add_argument(
        "--after-review-id",
        type=int,
        help="Ignore HEAD Copilot reviews up to and including this review ID",
    )

    p_threads = sub.add_parser("threads", help="Print unresolved review threads as JSON")
    _add_repo_args(p_threads)
    p_threads.add_argument("--pr", type=int)

    p_resolve = sub.add_parser("resolve", help="Reply to and resolve threads from a JSON file")
    _add_repo_args(p_resolve)
    p_resolve.add_argument(
        "file", help='JSON list of {thread_id, comment_id, reply}; "-" for stdin'
    )
    p_resolve.add_argument("--pr", type=int)

    p_ack = sub.add_parser(
        "ack",
        help="Acknowledge handled body findings or threadless change requests on the waited review",
    )
    _add_repo_args(p_ack)
    p_ack.add_argument(
        "--review-id",
        type=int,
        required=True,
        help="`review_id` or `decision_review_id` from `wait`",
    )
    p_ack.add_argument(
        "--kind",
        choices=sorted(ACK_KINDS),
        default="body_findings",
        help="Acknowledgement kind: body_findings (default) or changes_requested",
    )
    p_ack.add_argument(
        "--reason",
        required=True,
        help="Why the finding or change request is acknowledged (fixed or declined)",
    )
    p_ack.add_argument("--pr", type=int)

    p_rereq = sub.add_parser(
        "rerequest",
        help="Request a fresh Copilot review on the current PR HEAD",
    )
    _add_repo_args(p_rereq)
    p_rereq.add_argument("--pr", type=int)
    p_rereq.add_argument("--max-rounds", type=int, default=_default_max_rounds())

    sub.add_parser("gate", help="Stop-hook entrypoint (reads hook JSON on stdin)")

    p_reset = sub.add_parser("reset", help="Clear the review-loop marker")
    _add_repo_args(p_reset)

    args = parser.parse_args(argv)

    if args.command == "gate":
        print(cmd_gate(sys.stdin.read()))
        return 0

    explicit_repo = bool(getattr(args, "repo", None))
    cwd: Path | None = getattr(args, "repo_dir", None)

    if args.command == "reset":
        slug_for_marker = validate_repo_slug(args.repo) if explicit_repo else None
        mpath = marker_path(
            slug=slug_for_marker, explicit_repo=explicit_repo, repo_dir=cwd
        )
        mpath.unlink(missing_ok=True)
        print(json.dumps({"reset": True, "marker": str(mpath)}))
        return 0

    slug = repo_slug(args.repo, cwd=cwd)
    mpath = marker_path(slug=slug, explicit_repo=explicit_repo, repo_dir=cwd)
    pr = args.pr or current_pr_number(slug if explicit_repo else None, cwd=cwd)

    if args.command == "ack":
        return cmd_ack(
            pr, args.review_id, args.reason, kind=args.kind, marker_file=mpath
        )
    if args.command == "wait":
        summary = wait_for_review(
            pr,
            slug=slug,
            timeout_s=args.timeout,
            interval_s=args.interval,
            max_rounds=args.max_rounds,
            marker_file=mpath,
            after_review_id=args.after_review_id,
            cwd=cwd,
        )
        print(json.dumps(summary, indent=2))
    elif args.command == "threads":
        print(
            json.dumps(
                [asdict(t) for t in fetch_unresolved_threads(slug, pr, cwd=cwd)],
                indent=2,
            )
        )
    elif args.command == "resolve":
        raw = sys.stdin.read() if args.file == "-" else Path(args.file).read_text()
        print(json.dumps(resolve_threads(slug, pr, json.loads(raw), cwd=cwd), indent=2))
    elif args.command == "rerequest":
        try:
            res = rerequest_copilot_review(
                slug,
                pr,
                marker_file=mpath,
                max_rounds=args.max_rounds,
                cwd=cwd,
            )
        except ValueError as exc:
            print(json.dumps({"rerequested": False, "error": str(exc)}))
            return 1
        print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Unit tests for scripts/pr_review.py (stdlib unittest; 100% mocked `gh` calls)."""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import pr_review as prr  # noqa: E402

HEAD = "a" * 40
OLD = "b" * 40
SLUG = "borch-ai/kiln"


def make_review(
    login: str = "copilot-pull-request-reviewer[bot]",
    commit: str = HEAD,
    body: str = "0 open findings",
    rid: int = 1001,
    state: str = "COMMENTED",
) -> dict[str, Any]:
    return {
        "id": rid,
        "user": {"login": login},
        "commit_id": commit,
        "body": body,
        "state": state,
    }


def make_thread_node(
    tid: str = "T1",
    resolved: bool = False,
    cid: int = 11,
    path: str = "internal/cli/root.go",
    line: int = 42,
    body: str = "fix this",
) -> dict[str, Any]:
    return {
        "id": tid,
        "isResolved": resolved,
        "isOutdated": False,
        "comments": {
            "nodes": [
                {
                    "databaseId": cid,
                    "path": path,
                    "line": line,
                    "body": body,
                    "author": {"login": "copilot-pull-request-reviewer"},
                }
            ]
        },
    }


def threads_payload(*nodes: dict[str, Any]) -> dict[str, Any]:
    return {
        "data": {
            "repository": {
                "pullRequest": {"reviewThreads": {"nodes": list(nodes)}}
            }
        }
    }


class TestSlugAndMarker(unittest.TestCase):
    def test_validate_repo_slug(self) -> None:
        self.assertEqual(prr.validate_repo_slug("borch-ai/.github"), "borch-ai/.github")
        self.assertEqual(prr.validate_repo_slug("  borch-ai/kiln "), "borch-ai/kiln")
        for bad in ["", "borch-ai", "../evil", "borch-ai/..", "a/b/c", "a b/c"]:
            with self.assertRaises(ValueError):
                prr.validate_repo_slug(bad)

    def test_marker_path_precedence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            override = str(Path(tmp) / "custom.json")
            with mock.patch.dict(os.environ, {"BORCH_PR_MARKER": override}):
                self.assertEqual(prr.marker_path(slug=SLUG, explicit_repo=True), Path(override))

            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("BORCH_PR_MARKER", None)
                explicit = prr.marker_path(slug="borch-ai/powerword", explicit_repo=True)
                self.assertEqual(explicit.name, "borch-ai__powerword.json")
                self.assertIn("borch-ai", str(explicit))

                with mock.patch.object(prr, "git_dir", return_value=Path(tmp)):
                    local = prr.marker_path(slug=SLUG, explicit_repo=False)
                    self.assertEqual(local, Path(tmp) / prr.MARKER_NAME)


class TestCopilotReviewState(unittest.TestCase):
    def test_defaults(self) -> None:
        self.assertEqual(prr.DEFAULT_MAX_ROUNDS, 4)
        self.assertEqual(prr.DEFAULT_TIMEOUT_S, 1800)
        self.assertEqual(prr.MAX_CONSECUTIVE_TIMEOUTS, 2)

    def test_pending_and_login_filtering(self) -> None:
        self.assertEqual(prr.copilot_review_state([], HEAD), "pending")
        self.assertEqual(prr.copilot_review_state([make_review(commit=OLD)], HEAD), "pending")
        self.assertEqual(prr.copilot_review_state([make_review(login="octocat")], HEAD), "pending")
        self.assertEqual(
            prr.copilot_review_state([make_review(login="my-copilot-helper")], HEAD),
            "pending",
        )
        for login in ("copilot-pull-request-reviewer[bot]", "Copilot"):
            self.assertEqual(
                prr.copilot_review_state([make_review(login=login)], HEAD),
                "reviewed",
            )

    def test_failure_notice_and_overview_marker(self) -> None:
        quota = "Copilot was unable to review this pull request due to quota limit."
        self.assertEqual(prr.copilot_review_state([make_review(body=quota)], HEAD), "failed")
        quoted = "<!-- ccr-overview --> Copilot was unable to review quoted in prose"
        self.assertEqual(prr.copilot_review_state([make_review(body=quoted)], HEAD), "reviewed")

    def test_ignores_inactive_and_filters_after_review_id(self) -> None:
        for inactive in ("DISMISSED", "PENDING"):
            self.assertEqual(
                prr.copilot_review_state([make_review(state=inactive)], HEAD),
                "pending",
            )
        r1 = make_review(rid=1001, state="COMMENTED")
        r2 = make_review(rid=1005, state="APPROVED")
        self.assertEqual(
            prr.copilot_review_state([r1], HEAD, after_review_id=1001),
            "pending",
        )
        self.assertEqual(
            prr.copilot_review_state([r1, r2], HEAD, after_review_id=1001),
            "reviewed",
        )
        # Fallback when prior review was dismissed and absent from active list.
        r1_dismissed = make_review(rid=1001, state="DISMISSED")
        self.assertEqual(
            prr.latest_copilot_review([r1_dismissed, r2], HEAD, after_review_id=1001),
            r2,
        )

    def test_approval_state_and_body_findings(self) -> None:
        self.assertEqual(
            prr.copilot_approval_state(make_review(state="APPROVED")), ("APPROVED", True)
        )
        self.assertEqual(
            prr.copilot_approval_state(make_review(state="COMMENTED")), ("COMMENTED", False)
        )
        self.assertEqual(prr.copilot_approval_state(None), (None, False))

        body = (
            "<details><summary><strong>Previously missed (2)</strong></summary>"
            "<p>edge case x < 0</p></details>"
        )
        self.assertTrue(prr.has_body_findings(body))
        self.assertIn("x < 0", prr.review_text(body))
        self.assertFalse(
            prr.has_body_findings("<summary><strong>Previously missed (0)</strong></summary>")
        )


class TestCiClassifyAndRounds(unittest.TestCase):
    THREAD = [prr.Thread("T1", 1, "a.go", 1, "copilot", False, "bug")]

    def test_ci_state(self) -> None:
        self.assertEqual(prr.ci_state([]), "pending")
        self.assertEqual(prr.ci_state([{"bucket": "pass"}, {"bucket": "pending"}]), "pending")
        self.assertEqual(prr.ci_state([{"bucket": "pass"}, {"bucket": "fail"}]), "failed")
        self.assertEqual(prr.ci_state([{"bucket": "pass"}, {"bucket": "cancel"}]), "failed")
        self.assertEqual(prr.ci_state([{"bucket": "pass"}, {"bucket": "skipping"}]), "passed")

    def test_classify_statuses(self) -> None:
        self.assertEqual(
            prr.classify("reviewed", "passed", [], timed_out=False, round_num=1, max_rounds=4),
            "clean",
        )
        self.assertEqual(
            prr.classify(
                "reviewed", "passed", self.THREAD, timed_out=False, round_num=1, max_rounds=4
            ),
            "changes_needed",
        )
        self.assertEqual(
            prr.classify(
                "reviewed",
                "passed",
                [],
                timed_out=False,
                round_num=1,
                max_rounds=4,
                body_findings=True,
            ),
            "changes_needed",
        )
        self.assertEqual(
            prr.classify(
                "reviewed",
                "passed",
                [],
                timed_out=False,
                round_num=1,
                max_rounds=4,
                changes_requested=True,
            ),
            "changes_needed",
        )
        self.assertEqual(
            prr.classify(
                "failed", "passed", self.THREAD, timed_out=False, round_num=1, max_rounds=4
            ),
            "copilot_failed",
        )
        self.assertEqual(
            prr.classify("pending", "pending", [], timed_out=True, round_num=1, max_rounds=4),
            "timeout",
        )
        self.assertEqual(
            prr.classify(
                "reviewed", "passed", self.THREAD, timed_out=False, round_num=4, max_rounds=4
            ),
            "round_limit",
        )

    def test_next_round_and_acknowledge(self) -> None:
        self.assertEqual(prr.next_round(None, 1, HEAD), 1)
        marker = {"pr": 1, "head": HEAD, "round": 2}
        self.assertEqual(prr.next_round(marker, 1, HEAD), 2)
        self.assertEqual(prr.next_round(marker, 1, OLD), 3)
        self.assertEqual(prr.next_round({**marker, "rerequest_pending_round": True}, 1, HEAD), 3)
        self.assertEqual(prr.next_round(marker, 2, HEAD), 1)

        ack_marker = {
            "pr": 5,
            "head": HEAD,
            "review_id": 99,
            "decision_review_id": 98,
            "acked_reviews": [],
        }
        updated = prr.acknowledge(ack_marker, 5, 99, "Out of scope")
        self.assertTrue(prr.is_acknowledged(updated, 5, HEAD, 99, kind="body_findings"))
        self.assertFalse(prr.is_acknowledged(updated, 5, HEAD, 99, kind="changes_requested"))
        self.assertFalse(prr.is_acknowledged(updated, 5, OLD, 99, kind="body_findings"))

        with self.assertRaisesRegex(ValueError, "not a valid body_findings review"):
            prr.acknowledge(ack_marker, 5, 100, "wrong id")
        with self.assertRaisesRegex(ValueError, "not a valid changes_requested review"):
            prr.acknowledge(ack_marker, 5, 99, "wrong decision id", kind="changes_requested")
        with self.assertRaisesRegex(ValueError, "invalid ack kind"):
            prr.acknowledge(ack_marker, 5, 99, "bad kind", kind="other")
        with self.assertRaisesRegex(ValueError, "requires a reason"):
            prr.acknowledge(ack_marker, 5, 99, "   ")


class TestGateDecision(unittest.TestCase):
    def _active(self, blocks: int = 0, status: str = "changes_needed") -> dict[str, Any]:
        return {
            "pr": 7,
            "round": 2,
            "max_rounds": 4,
            "status": status,
            "state": "active",
            "gate_blocks": blocks,
        }

    def test_blocks_normal_completion_and_timeout_hint(self) -> None:
        out, updated = prr.gate_decision(
            {"terminationReason": "NO_TOOL_CALL", "fullyIdle": True},
            self._active(),
            disabled=False,
        )
        self.assertEqual(out["decision"], "continue")
        self.assertIsNotNone(updated)
        self.assertEqual(updated["gate_blocks"], 1)  # type: ignore[index]

        out_to, updated_to = prr.gate_decision(
            {"terminationReason": "NO_TOOL_CALL", "fullyIdle": True},
            self._active(status="timeout"),
            disabled=False,
        )
        self.assertEqual(out_to["decision"], "continue")
        self.assertIn("timed out", out_to["reason"])
        self.assertEqual(updated_to["gate_blocks"], 1)  # type: ignore[index]

    def test_allows_escape_hatches(self) -> None:
        for reason in ("USER_CANCELED", "ERROR", "MAX_INVOCATIONS", "MAX_TOKEN_BUDGET_EXCEEDED"):
            out, updated = prr.gate_decision(
                {"terminationReason": reason, "fullyIdle": True},
                self._active(),
                disabled=False,
            )
            self.assertEqual(out, {"decision": "allow"})
            self.assertIsNone(updated)

        self.assertEqual(
            prr.gate_decision({"fullyIdle": False}, self._active(), disabled=False)[0],
            {"decision": "allow"},
        )
        self.assertEqual(
            prr.gate_decision({}, self._active(), disabled=True)[0],
            {"decision": "allow"},
        )
        self.assertEqual(
            prr.gate_decision(
                {}, self._active(blocks=prr.MAX_GATE_BLOCKS), disabled=False
            )[0],
            {"decision": "allow"},
        )

    def test_cmd_gate_fails_open_and_honors_env_disable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mfile = Path(tmp) / "m.json"
            prr.write_marker(mfile, self._active())
            with mock.patch.dict(os.environ, {"BORCH_PR_MARKER": str(mfile)}):
                self.assertEqual(json.loads(prr.cmd_gate("{bad-json"))["decision"], "allow")
                with mock.patch.dict(os.environ, {"BORCH_PR_GATE": "off"}):
                    self.assertEqual(
                        json.loads(prr.cmd_gate('{"terminationReason": "NO_TOOL_CALL"}'))[
                            "decision"
                        ],
                        "allow",
                    )


class TestWaitRerequestAndResolve(unittest.TestCase):
    def test_wait_clean_approved_vs_unapproved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            m_approved = Path(tmp) / "m1.json"
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(
                    prr, "fetch_reviews", return_value=[make_review(state="APPROVED")]
                ),
                mock.patch.object(
                    prr, "fetch_checks", return_value=[{"name": "CI", "bucket": "pass"}]
                ),
                mock.patch.object(prr, "fetch_unresolved_threads", return_value=[]),
            ):
                s1 = prr.wait_for_review(
                    71,
                    slug=SLUG,
                    marker_file=m_approved,
                    clock=lambda: 0.0,
                    sleep=lambda _s: None,
                )
            self.assertEqual(s1["status"], "clean")
            self.assertTrue(s1["copilot_approved"])
            self.assertEqual(s1["copilot_review_state"], "APPROVED")
            self.assertEqual(s1["max_rounds"], 4)
            self.assertEqual(prr.read_marker(m_approved)["state"], "done")  # type: ignore[index]

            m_comment = Path(tmp) / "m2.json"
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(
                    prr, "fetch_reviews", return_value=[make_review(state="COMMENTED")]
                ),
                mock.patch.object(
                    prr, "fetch_checks", return_value=[{"name": "CI", "bucket": "pass"}]
                ),
                mock.patch.object(prr, "fetch_unresolved_threads", return_value=[]),
            ):
                s2 = prr.wait_for_review(
                    72,
                    slug=SLUG,
                    marker_file=m_comment,
                    clock=lambda: 0.0,
                    sleep=lambda _s: None,
                )
            self.assertEqual(s2["status"], "clean")
            self.assertFalse(s2["copilot_approved"])
            self.assertEqual(s2["copilot_review_state"], "COMMENTED")

    def test_rerequest_arms_wait_and_increments_round_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mfile = Path(tmp) / "m_rereq.json"
            # Round 1 completed with COMMENTED + 1 thread (later declined & resolved, no new commit).
            r1 = make_review(rid=2001, state="COMMENTED", body="1 nit")
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(prr, "fetch_reviews", return_value=[r1]),
                mock.patch.object(
                    prr, "fetch_checks", return_value=[{"name": "CI", "bucket": "pass"}]
                ),
                mock.patch.object(
                    prr,
                    "fetch_unresolved_threads",
                    return_value=[prr.Thread("T1", 11, "a.go", 1, "copilot", False, "nit")],
                ),
            ):
                round1 = prr.wait_for_review(
                    64, slug=SLUG, marker_file=mfile, clock=lambda: 0.0, sleep=lambda _s: None
                )
            self.assertEqual(round1["status"], "changes_needed")
            self.assertEqual(round1["round"], 1)

            # Request a fresh Copilot review on the same HEAD.
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(prr, "fetch_reviews", return_value=[r1]),
                mock.patch.object(prr, "run_gh", return_value="{}") as mock_gh,
            ):
                res = prr.rerequest_copilot_review(SLUG, 64, marker_file=mfile)

            self.assertTrue(res["rerequested"])
            self.assertEqual(res["wait_after_review_id"], 2001)
            mock_gh.assert_called_once_with(
                [
                    "api",
                    "-X",
                    "POST",
                    f"repos/{SLUG}/pulls/64/requested_reviewers",
                    "-f",
                    "reviewers[]=copilot-pull-request-reviewer[bot]",
                ],
                cwd=None,
            )

            # Next wait polls once while only r1 exists, then completes when r2 (APPROVED) arrives.
            r2 = make_review(rid=2005, state="APPROVED", body="No open issues")
            review_seq = iter([[r1], [r1, r2]])
            sleeps: list[float] = []
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(prr, "fetch_reviews", side_effect=lambda _s, _p, cwd=None: next(review_seq)),
                mock.patch.object(
                    prr, "fetch_checks", return_value=[{"name": "CI", "bucket": "pass"}]
                ),
                mock.patch.object(prr, "fetch_unresolved_threads", return_value=[]),
            ):
                round2 = prr.wait_for_review(
                    64,
                    slug=SLUG,
                    marker_file=mfile,
                    clock=lambda: 0.0,
                    sleep=sleeps.append,
                )

            self.assertEqual(len(sleeps), 1)
            self.assertEqual(round2["status"], "clean")
            self.assertEqual(round2["round"], 2)
            self.assertTrue(round2["copilot_approved"])
            self.assertEqual(round2["review_id"], 2005)
            final_marker = prr.read_marker(mfile)
            self.assertIsNotNone(final_marker)
            self.assertIsNone(final_marker["wait_after_review_id"])  # type: ignore[index]
            self.assertFalse(final_marker["rerequest_pending_round"])  # type: ignore[index]

    def test_rerequest_after_dismissed_review_tracks_boundary_and_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mfile = Path(tmp) / "m_dismissed_rereq.json"
            prr.write_marker(
                mfile,
                {
                    "pr": 65,
                    "head": HEAD,
                    "round": 1,
                    "max_rounds": 4,
                    "status": "changes_needed",
                    "state": "active",
                    "acked_reviews": [],
                },
            )
            dismissed = make_review(rid=2501, state="DISMISSED", body="Old dismissed review")
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(prr, "fetch_reviews", return_value=[dismissed]),
                mock.patch.object(prr, "run_gh", return_value="{}"),
            ):
                res = prr.rerequest_copilot_review(SLUG, 65, marker_file=mfile)

            self.assertEqual(res["wait_after_review_id"], 2501)
            marker = prr.read_marker(mfile)
            self.assertIsNotNone(marker)
            self.assertTrue(marker["rerequest_pending_round"])  # type: ignore[index]

            r_new = make_review(rid=2505, state="APPROVED", body="Approved")
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(prr, "fetch_reviews", return_value=[dismissed, r_new]),
                mock.patch.object(
                    prr, "fetch_checks", return_value=[{"name": "CI", "bucket": "pass"}]
                ),
                mock.patch.object(prr, "fetch_unresolved_threads", return_value=[]),
            ):
                summary = prr.wait_for_review(
                    65, slug=SLUG, marker_file=mfile, clock=lambda: 0.0, sleep=lambda _s: None
                )
            self.assertEqual(summary["status"], "clean")
            self.assertEqual(summary["round"], 2)
            self.assertTrue(summary["copilot_approved"])

    def test_rerequest_after_timeout_without_review_still_increments_round(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mfile = Path(tmp) / "m_timeout_rereq.json"
            prr.write_marker(
                mfile,
                {
                    "pr": 67,
                    "head": HEAD,
                    "round": 1,
                    "max_rounds": 4,
                    "status": "timeout",
                    "consecutive_timeouts": 1,
                    "state": "active",
                    "acked_reviews": [],
                },
            )
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(prr, "fetch_reviews", return_value=[]),
                mock.patch.object(prr, "run_gh", return_value="{}"),
            ):
                res = prr.rerequest_copilot_review(SLUG, 67, marker_file=mfile)

            self.assertIsNone(res["wait_after_review_id"])
            marker = prr.read_marker(mfile)
            self.assertIsNotNone(marker)
            self.assertTrue(marker["rerequest_pending_round"])  # type: ignore[index]

            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(
                    prr, "fetch_reviews", return_value=[make_review(rid=2601, state="APPROVED")]
                ),
                mock.patch.object(
                    prr, "fetch_checks", return_value=[{"name": "CI", "bucket": "pass"}]
                ),
                mock.patch.object(prr, "fetch_unresolved_threads", return_value=[]),
            ):
                summary = prr.wait_for_review(
                    67, slug=SLUG, marker_file=mfile, clock=lambda: 0.0, sleep=lambda _s: None
                )
            self.assertEqual(summary["status"], "clean")
            self.assertEqual(summary["round"], 2)
            self.assertTrue(summary["copilot_approved"])

    def test_rerequest_rejects_exhausted_or_terminal_marker_before_gh(self) -> None:
        self.assertEqual(
            prr.classify("reviewed", "passed", [], timed_out=False, round_num=5, max_rounds=4),
            "round_limit",
        )
        with tempfile.TemporaryDirectory() as tmp:
            for name, marker in (
                (
                    "at_cap",
                    {"pr": 66, "head": HEAD, "round": 4, "max_rounds": 4, "status": "clean", "state": "done"},
                ),
                (
                    "round_limit",
                    {"pr": 66, "head": HEAD, "round": 4, "max_rounds": 4, "status": "round_limit", "state": "done"},
                ),
                (
                    "copilot_failed",
                    {"pr": 66, "head": HEAD, "round": 1, "max_rounds": 4, "status": "copilot_failed", "state": "done"},
                ),
            ):
                mfile = Path(tmp) / f"{name}.json"
                prr.write_marker(mfile, marker)
                with (
                    mock.patch.object(prr, "run_gh") as mock_gh,
                    mock.patch.object(prr, "head_sha") as mock_head,
                ):
                    with self.assertRaises(ValueError):
                        prr.rerequest_copilot_review(SLUG, 66, marker_file=mfile)
                    mock_gh.assert_not_called()
                    mock_head.assert_not_called()

            # Verify CLI exits 1 with structured JSON when cap is reached.
            cap_marker = Path(tmp) / "at_cap.json"
            buf = io.StringIO()
            with (
                mock.patch.dict(os.environ, {"BORCH_PR_MARKER": str(cap_marker)}),
                redirect_stdout(buf),
            ):
                rc = prr.main(["rerequest", "--repo", SLUG, "--pr", "66"])
            self.assertEqual(rc, 1)
            payload = json.loads(buf.getvalue())
            self.assertFalse(payload["rerequested"])
            self.assertIn("round cap", payload["error"])

    def test_timeout_retry_and_round_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mfile = Path(tmp) / "m_to.json"
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(prr, "fetch_reviews", return_value=[]),
                mock.patch.object(
                    prr, "fetch_checks", return_value=[{"name": "CI", "bucket": "pass"}]
                ),
                mock.patch.object(prr, "fetch_unresolved_threads", return_value=[]),
            ):
                t1 = iter([0.0, 2000.0, 2000.0])
                s1 = prr.wait_for_review(
                    17,
                    slug=SLUG,
                    timeout_s=10,
                    marker_file=mfile,
                    clock=lambda: next(t1),
                    sleep=lambda _s: None,
                )
                self.assertEqual(s1["status"], "timeout")
                self.assertEqual(s1["consecutive_timeouts"], 1)
                self.assertEqual(prr.read_marker(mfile)["state"], "active")  # type: ignore[index]

                t2 = iter([0.0, 2000.0, 2000.0])
                s2 = prr.wait_for_review(
                    17,
                    slug=SLUG,
                    timeout_s=10,
                    marker_file=mfile,
                    clock=lambda: next(t2),
                    sleep=lambda _s: None,
                )
                self.assertEqual(s2["status"], "timeout")
                self.assertEqual(s2["round"], 1)
                self.assertEqual(s2["consecutive_timeouts"], 2)
                self.assertEqual(prr.read_marker(mfile)["state"], "done")  # type: ignore[index]

            # Round limit hit at round 4 with unresolved thread.
            m_cap = Path(tmp) / "m_cap.json"
            prr.write_marker(m_cap, {"pr": 18, "head": OLD, "round": 3, "acked_reviews": []})
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(prr, "fetch_reviews", return_value=[make_review()]),
                mock.patch.object(
                    prr, "fetch_checks", return_value=[{"name": "CI", "bucket": "pass"}]
                ),
                mock.patch.object(
                    prr,
                    "fetch_unresolved_threads",
                    return_value=[prr.Thread("T1", 11, "a.go", 1, "copilot", False, "bug")],
                ),
            ):
                capped = prr.wait_for_review(
                    18, slug=SLUG, marker_file=m_cap, clock=lambda: 0.0, sleep=lambda _s: None
                )
            self.assertEqual(capped["status"], "round_limit")
            self.assertEqual(capped["round"], 4)
            self.assertEqual(prr.read_marker(m_cap)["state"], "done")  # type: ignore[index]

    def test_changes_requested_body_findings_and_dismissal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mfile = Path(tmp) / "m_cr.json"
            body = (
                "<details><summary><strong>Previously missed (1)</strong></summary>"
                "<p>Separate finding</p></details>"
            )
            with (
                mock.patch.object(prr, "head_sha", return_value=HEAD),
                mock.patch.object(
                    prr,
                    "fetch_reviews",
                    return_value=[make_review(rid=3001, state="CHANGES_REQUESTED", body=body)],
                ),
                mock.patch.object(
                    prr, "fetch_checks", return_value=[{"name": "CI", "bucket": "pass"}]
                ),
                mock.patch.object(prr, "fetch_unresolved_threads", return_value=[]),
            ):
                s = prr.wait_for_review(
                    20, slug=SLUG, marker_file=mfile, clock=lambda: 0.0, sleep=lambda _s: None
                )
                self.assertEqual(s["status"], "changes_needed")
                self.assertTrue(s["changes_requested"])
                self.assertTrue(s["body_findings"])

                # Ack changes_requested only: body_findings still blocks.
                prr.write_marker(
                    mfile,
                    prr.acknowledge(
                        prr.read_marker(mfile),
                        20,
                        3001,
                        "Addressed",
                        kind="changes_requested",
                    ),
                )
                s_half = prr.wait_for_review(
                    20, slug=SLUG, marker_file=mfile, clock=lambda: 0.0, sleep=lambda _s: None
                )
                self.assertEqual(s_half["status"], "changes_needed")
                self.assertFalse(s_half["changes_requested"])
                self.assertTrue(s_half["body_findings"])

                # Ack body_findings too: now clean.
                prr.write_marker(
                    mfile,
                    prr.acknowledge(
                        prr.read_marker(mfile),
                        20,
                        3001,
                        "Declined",
                        kind="body_findings",
                    ),
                )
                s_done = prr.wait_for_review(
                    20, slug=SLUG, marker_file=mfile, clock=lambda: 0.0, sleep=lambda _s: None
                )
                self.assertEqual(s_done["status"], "clean")

    def test_resolve_threads_validates_before_mutating(self) -> None:
        with (
            mock.patch.object(prr, "run_gh") as mock_run,
            mock.patch.object(prr, "gh_json") as mock_json,
        ):
            with self.assertRaisesRegex(ValueError, "requires comment_id"):
                prr.resolve_threads(
                    SLUG,
                    71,
                    [
                        {"thread_id": "T1", "comment_id": 10, "reply": "ok"},
                        {"thread_id": "T2", "reply": "missing comment_id"},
                    ],
                )
            mock_run.assert_not_called()
            mock_json.assert_not_called()

        with (
            mock.patch.object(prr, "run_gh", return_value="{}") as mock_run,
            mock.patch.object(
                prr,
                "gh_json",
                return_value={"data": {"resolveReviewThread": {"thread": {"isResolved": True}}}},
            ) as mock_json,
        ):
            res = prr.resolve_threads(
                SLUG, 71, [{"thread_id": "T1", "comment_id": 10, "reply": "Fixed"}]
            )
            self.assertEqual(res, [{"thread_id": "T1", "replied": True, "resolved": True}])
            mock_run.assert_called_once()
            mock_json.assert_called_once()

    def test_parse_threads_skips_resolved(self) -> None:
        payload = threads_payload(
            make_thread_node("T1", resolved=False),
            make_thread_node("T2", resolved=True),
        )
        threads = prr.parse_threads(payload)
        self.assertEqual([t.thread_id for t in threads], ["T1"])

    def test_cli_main_routing_with_explicit_repo(self) -> None:
        buf = io.StringIO()
        with (
            mock.patch.object(prr, "fetch_unresolved_threads", return_value=[]) as mock_threads,
            redirect_stdout(buf),
        ):
            rc = prr.main(["threads", "--repo", "borch-ai/kiln", "--pr", "71"])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(buf.getvalue()), [])
        mock_threads.assert_called_once_with("borch-ai/kiln", 71, cwd=None)

        buf2 = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            mfile = Path(tmp) / "m.json"
            prr.write_marker(mfile, {"state": "active"})
            with mock.patch.dict(os.environ, {"BORCH_PR_MARKER": str(mfile)}):
                with redirect_stdout(buf2):
                    rc2 = prr.main(["reset", "--repo", "borch-ai/kiln"])
            self.assertEqual(rc2, 0)
            self.assertTrue(json.loads(buf2.getvalue())["reset"])
            self.assertFalse(mfile.exists())


if __name__ == "__main__":
    unittest.main()

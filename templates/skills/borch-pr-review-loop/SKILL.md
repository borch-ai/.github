---
name: borch-pr-review-loop
description: >-
  Run the org-wide 4-round GitHub Copilot Lite PR approval loop across borch-ai repositories
  (wait -> triage -> batch fix -> resolve threads -> rerequest/re-wait -> hand off).
---

# Borch-AI PR Review Loop (4-Round `Lite` Approval Standard)

All active **borch-ai** repositories default to **`Lite`** Copilot review effort with org-wide Copilot approvals enabled, `review_on_push: true`, and `review_draft_pull_requests: false`. This skill drives any PR from ready-for-review to formal approval (`copilot_approved: true`) or the **4-round maximum cap** (`DEFAULT_MAX_ROUNDS = 4`, overridable via `BORCH_PR_MAX_ROUNDS`) using **one blocking wait per round**—never poll with shell `sleep` loops.

## Invocation

- **Taskfile repositories** (including `taskfiles/pr-review.yml`):
  - `task pr-wait [PR=<n>] [REPO=<owner/repo>]`
  - `task pr-threads [PR=<n>] [REPO=<owner/repo>]`
  - `task pr-resolve FILE=<scratch-path> [PR=<n>] [REPO=<owner/repo>]`
  - `task pr-ack REVIEW=<id> REASON="<reason>" [KIND=body_findings|changes_requested] [PR=<n>] [REPO=<owner/repo>]`
  - `task pr-rerequest [PR=<n>] [REPO=<owner/repo>]`
  - `task pr-loop-reset [REPO=<owner/repo>]`
- **Makefile / direct invocation** (zero-dependency Python stdlib + `gh` CLI):
  - `python3 ~/.local/share/borch-ai/pr_review.py <wait|threads|resolve|ack|rerequest|reset> [--repo owner/repo] [--pr <n>]`

## Hard Guardrails

- **Maximum 4 review rounds per PR.** Never loop past Round 4—hand off remaining items to the human.
- **One batched push per round:** Fix all valid findings from a round in one commit/push so you never trigger redundant reviews.
- **Draft PRs for WIP:** Open incomplete work as a Draft PR (`review_draft_pull_requests: false`) and mark Ready only after the local verification gate passes (`task all` or `make all`).
- **Never auto-merge:** Never call `gh pr merge` or `--admin`.

## Workflow

### 1. Wait for Copilot + CI (Background Blocking Call)

After opening or pushing to a ready PR, run `task pr-wait` (or `pr_review.py wait`) **in the background** and end your turn to wait for completion:

```bash
task pr-wait PR=<n>
```

Inspect the JSON output: `status`, `round`/`max_rounds`, `consecutive_timeouts`, `copilot_review_state`, `copilot_approved`, `changes_requested`, `ci`, `failing_checks`, `unresolved_threads[]`, `body_findings`, `review_id`, `decision_review_id`, `copilot_review`, and `decision_review`.

### 2. Route on `status`

| `status` | Meaning | Next Step |
|---|---|---|
| `clean` | Copilot reviewed HEAD, 0 unresolved threads, no unacked body findings or change requests, CI passed | **Hand off** (Step 6) |
| `changes_needed` | Unresolved threads, body findings, unacked `CHANGES_REQUESTED`, and/or failing CI | **Triage** (Step 3) |
| `copilot_failed` | Copilot could not review (e.g. quota limit) | **Hand off** (do not retry) |
| `timeout` | Review or CI did not finish in time (`consecutive_timeouts < 2`) | **Re-wait** (Step 1; same HEAD does not increment `round`). Hand off if `consecutive_timeouts >= 2` |
| `round_limit` | Changes still needed at max round (default `4`) | **Hand off** with remaining threads/checks |

### 3. Triage Every Finding

- **Fix + regression test:** Real bugs, security/secret leaks, invariant violations, or failing CI checks.
- **Replan:** If Copilot exposes a genuine spec or architecture conflict, pause (`task pr-loop-reset`) and surface the tradeoff to the human instead of papering over it.
- **Decline:** Out-of-scope refactors, diminishing-returns style nits, or contrived edge cases (especially in Rounds 2–4). Give a concise one-line rationale, log worthwhile follow-ups as GitHub Issues, and still resolve the thread.

### 4. Verify Locally Before Pushing

Run the repository's full local verification gate before pushing:

- Taskfile repos: `task all`
- Go Makefile repos: `make all`
- Python repos without Taskfile: `uv run pytest` or `python3 -m unittest discover -s tests`

### 5. Push (or Rerequest), Reply & Resolve

1. Commit and push fixes in one batch (if code or docs changed).
2. Write a JSON resolution payload in a scratch directory (never commit it to the repo):

   ```json
   [
     {"thread_id": "PRRT_...", "comment_id": 123, "reply": "Fixed in <sha>: <summary>."},
     {"thread_id": "PRRT_...", "comment_id": 456, "reply": "Declined: <one-line reason>."}
   ]
   ```

   Then resolve all threads:

   ```bash
   task pr-resolve PR=<n> FILE=<scratch-path>
   ```

3. For body-only findings (`body_findings: true`) or threadless change requests (`changes_requested: true`), acknowledge with `task pr-ack` using the exact `review_id` / `decision_review_id` from `wait`.
4. **No-code rounds (declined threads only, HEAD did not move):** Run `task pr-rerequest PR=<n>` before looping back to Step 1 so Copilot runs a fresh `Lite` approval check on HEAD and `pr-wait` waits for the new review instead of returning the old one.
5. Loop back to **Step 1**.

### 6. Hand-Off

Report to the human:

- PR URL, final `status`, rounds used (`<= 4`), CI status, and unresolved thread count.
- Effective Copilot decision (`copilot_review_state` / `copilot_approved`): report **ready for clean squash-merge** when `status == "clean"` and `copilot_approved: true`, or **clean (`0` open issues) awaiting human sign-off** when `status == "clean"` and `copilot_approved: false`.
- Concise per-round changelog plus any declined findings or follow-up issues filed.

## Stop Hook Escape Hatch

If configured as a `Stop` hook, `pr_review.py gate` blocks normal turn completion while the loop marker is `active` (allowing stops when background tasks run, on cancel/error, or after 3 blocks). To pause intentionally, run `task pr-loop-reset` or set `BORCH_PR_GATE=off`.

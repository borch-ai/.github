# Borch-AI Operating Policy & Guardrails

This file holds durable **borch-ai** engineering strategy, repository tiers, and operating guardrails. See [`COMPANY.md`](./COMPANY.md) for the governing **Borch, LLC** company charter (mission, Three-Rung Financial Ladder, Q1–Q3 2027 horizon gates, and anti-axe-sharpening rules) and [`docs/governance/board-protocol.md`](./docs/governance/board-protocol.md) for the Monthly Board of Directors review cadence. **GitHub Issues are the single source of truth for the live task queue, epics, and backlog** so multi-agent work never contends on a single Markdown checklist.

Per `kiln/STRATEGY.md`, **Era 1** has one objective: prove the automated publishing loop (`Kiln -> Pithos -> KDP`) by shipping 3 books end-to-end and calibrating the Anxiety Index.

## Operating Guardrails

- **Strict WIP Limit:** 1 active task at a time (at most 2 open PRs org-wide). Do not start Task N+1 until Task N is merged to `main` and local clones are back on `main`.
- **Repository Tiers:**
  - **Tier 1 (Active — Era 1 Critical Path):** `kiln`, `pithos`, `powerword`, `lighthouse`, `.github`, `kiln-validate-pages`.
  - **Tier 2 (Frozen until Book #1 ships — kept live, not archived):** `aeolian`, `daedalus`, `lamplighter` (Dependabot set to grouped monthly updates; `lamplighter` decoupled from publishing critical path).
  - **Tier 3 (Non-Core / Archived):** `inkling`, `trains`, and `clout-chaser` (personal tools; non-core), `empty-boi` (archived).
- **Publishing Cadence & Feedback Loop:** Cap KDP book releases at **≤3 books/year (~1/quarter)** to protect KDP account health, keep imprint quality high, and leave 30–90 days of real post-launch signal between releases. Run more cheap scouts and Fake Door validation tests (target 6–10/year) for demand sample size, and only forge the top 3 winners.
- **Stage Gate Policy:** Stage 2 is unlocked while Book #1 is in proof; Stage 3 (Era 2+) remains frozen until Book #1 is live on KDP with 30–60 days of real BSR/sales telemetry and Stage 2 priorities are clear (keeping strict `WIP = 1`).
- **Just-in-Time Planning:** Keep per-repo `ROADMAP.md` as a phase overview; do not author detailed `plans/*.md` specs more than 1 task ahead.
- **Copilot Code Review Policy:** All repos default to **`Lite`** review effort (org ceiling `Balanced`; `powerword` capped at `Lite`) with org-wide Copilot PR approvals enabled, drafts excluded, per-repo `.github/copilot-instructions.md` + path-scoped `.github/instructions/*.instructions.md` focus rules, and a **maximum 4 review rounds per PR** (targeting formal Copilot approval). Fix real bugs and security defects, reply to and resolve all review threads, log diminishing-returns nits as follow-up GitHub Issues, and ship.
- **Weekly 15-Minute Friday Hygiene Sweep:** Merge grouped weekly Dependabot PRs, verify open PRs org-wide are 0–2, triage open GitHub Issues, confirm all local clones are on clean `main`, and log one external-world touchpoint (per [`docs/governance/board-protocol.md`](./docs/governance/board-protocol.md)).

---

## Live Task Queue (GitHub Issues)

Query active work across the organization:

```bash
gh search issues --owner borch-ai --state open
```

Track issue status and relationships with native GitHub sidebar metadata (`Type`, `Priority`, `Effort`, `Sub-issues`, and `Blocked by` dependencies) and close issues via `Closes #<number>` (same repository) or `Closes owner/repo#<number>` (cross-repository) in PR descriptions rather than maintaining task checklists in Git.

### Active Entry Points

- **Era 1 Closeout & Validation:**
  - [`borch-ai/kiln#73`](https://github.com/borch-ai/kiln/issues/73) — Stage `1.5`: Book #1 physical proof, KDP go-live, and initial BSR telemetry closeout
  - [`borch-ai/kiln#74`](https://github.com/borch-ai/kiln/issues/74) — Paid Validation Waves 1–3 (`u/sinopepress` Reddit Ads vs. Meta Ads bakeoff and post-launch Amazon Ads)
- **Stage 2 Epics & Hardening:**
  - [`borch-ai/.github#85`](https://github.com/borch-ai/.github/issues/85) — Epic: Board of Directors automation & monthly company scorecard (`#86` signal collector, `#87` monthly Draft PR workflow)
  - [`borch-ai/.github#59`](https://github.com/borch-ai/.github/issues/59) — Epic: Standardize `Lite` Copilot review, 4-round approval loop, and path-scoped instructions across `borch-ai`
  - [`borch-ai/.github#61`](https://github.com/borch-ai/.github/issues/61) — Epic: Stage `2.3` Taskfile rollout across `borch-ai`
  - [`borch-ai/powerword#228`](https://github.com/borch-ai/powerword/issues/228) & [`borch-ai/kiln#75`](https://github.com/borch-ai/kiln/issues/75) — Stage `2.1`: `pw-mcp-trends` `api_key` redaction and `kiln scout` signal quality, longitudinal snapshots, and Book Retro loop
  - [`borch-ai/kiln#76`](https://github.com/borch-ai/kiln/issues/76) & [`borch-ai/kiln#77`](https://github.com/borch-ai/kiln/issues/77) — Stage `2.2`: OS keychain `kiln credentials` store (`3.20`) and Lighthouse `audit.jsonl` sync (`4.5`)
  - [`borch-ai/powerword#229`](https://github.com/borch-ai/powerword/issues/229) & [`borch-ai/powerword#230`](https://github.com/borch-ai/powerword/issues/230) — Stage `2.4`–`2.5`: `pw-mcp-epub` standalone MCP extraction pilot and versioned `macos-computer-use` MCP server
- **Stage 3 Frozen Backlog (Era 2+):**
  - [`borch-ai/.github#63`](https://github.com/borch-ai/.github/issues/63) — Stage `3` frozen backlog (`3.1`–`3.6`, including Powerword MCP extraction Waves 1–3; blocked by `kiln#73`)

---

## Historical Archive

Completed Dec 2026 org recovery milestones and Stage `1.1`–`1.4` Book #1 critical-path deliveries (`kiln` PRs `#48`, `#49`, `#50`, `#52`; `powerword` PRs `#213`, `#215`) are preserved in Git history (`git log -p PUNCHLIST.md`).

# Borch-AI Shipping Punchlist

This is the single versioned execution tracker across the **borch-ai** organization. Per `kiln/STRATEGY.md`, **Era 1** has one objective: prove the automated publishing loop (`Kiln -> Pithos -> KDP`) by shipping 3 books end-to-end and calibrating the Anxiety Index.

## Operating Guardrails

- **Strict WIP Limit:** 1 active task at a time (at most 2 open PRs org-wide). Do not start Task N+1 until Task N is merged to `main` and local clones are back on `main`.
- **Repository Tiers:**
  - **Tier 1 (Active — Era 1 Critical Path):** `kiln`, `pithos`, `powerword`, `lighthouse`, `.github`, `kiln-validate-pages`.
  - **Tier 2 (Frozen until Book #1 ships — kept live, not archived):** `aeolian`, `daedalus`, `lamplighter` (Dependabot set to grouped monthly updates; `lamplighter` decoupled from publishing critical path).
  - **Tier 3 (Non-Core / Archived):** `inkling` and `clout-chaser` (personal tools; non-core), `empty-boi` (archived).
- **Just-in-Time Planning:** Keep per-repo `ROADMAP.md` as a phase overview; do not author detailed `plans/*.md` specs more than 1 task ahead.
- **Copilot Review Cap:** Maximum 2 review rounds per PR; fix real bugs/security issues, log nits as follow-ups, and ship.
- **Weekly 15-Minute Friday Hygiene Sweep:** Merge grouped weekly Dependabot PRs, verify open PRs org-wide are 0–2, and confirm all local clones are on clean `main`.

---

## Completed Foundation (Dec 2026 Recovery & Org Reset)

- [x] **Org Governance Reset:** Set solo-operator ruleset (`required_approving_review_count: 0`), enabled `delete_branch_on_merge` and `allow_auto_merge` org-wide, fixed stale `Analyze (Go) / CodeQL Analysis` check context in `powerword`, archived `empty-boi`, and pruned 57 merged/obsolete remote branches, 93 obsolete local branches, and 9 obsolete stashes.
- [x] **CI & Dependabot Standardization:** Released `.github` `v0.5.1` (Tasks 2.3 & 2.4 merged), pinned Tier 1 & Go Tier 2 repos to `v0.5.1`, bumped Go toolchain to `1.26.12` + `golang.org/x/net@v0.64.0` to clear `GO-2026-*` CVEs, switched active repos to weekly grouped Dependabot and frozen repos to monthly grouped Dependabot, and cleared the 43-PR stale Dependabot backlog.
- [x] **Stalled Human PRs & Hygiene Rollups Cleared:**
  - `.github`: PR `#42` (Task 2.3 Makefile shim & migration guide), PR `#43` (Task 2.4 Task-aware Go CI workflows), PR `#45` (GitHub Actions group update), PR `#46` (versioned `PUNCHLIST.md`) — merged into `main`.
  - `powerword`: PR `#196` (Task 5.13 `powerword doctor`), PR `#197` (Dependabot rollup), PR `#200` (MCP transport & payload bounds), PR `#211` (Go 1.26.12 / CVE / shellcheck / Dependabot hygiene), PR `#212` (Actions rollup) — merged into `main`.
  - `kiln`: PR `#36` (Task 3.10 `kiln doctor`), PR `#40` (Task 3.16 `kiln validate` E2E test), PR `#45` (Task 3.19 `pw-mcp-amazon` competition signal), PR `#43` (Task 4.1 `pw-mcp-pithos` client integration), PR `#46` (Dependabot & ROADMAP reconciliation), PR `#47` (Go deps rollup) — merged into `main`.
  - `pithos`: PR `#114` (Task 5.47 `pithos cache`), PR `#129` (Go 1.26.12 / deps / workflow pin / weekly Dependabot), PR `#130` (Actions rollup), PR `#131` (Go deps rollup) — merged into `main`.
  - `lighthouse`: PR `#24` (Task 2.12 self-telemetry), PR `#30` (Go 1.26.12 / workflow pin / Dockerfile `hadolint` fix / weekly Dependabot) — merged into `main`.
  - `daedalus`: PR `#7` (Task 1.5 duplication heuristics), PR `#11` (freeze-mode monthly Dependabot & Go 1.26.12) — merged into `main`.
  - `aeolian`: PR `#42` (freeze-mode monthly Dependabot & Go 1.26.12), PR `#43` (Go deps rollup) — merged into `main`.
  - `lamplighter`: PR `#133` (Task 2.23 E2E QR tunnel test), PR `#162` (freeze-mode monthly Dependabot), PRs `#163`, `#164`, `#167`, `#168` (dependency updates) — merged into `main`.
  - `inkling`: PR `#9` (Hypothesis property tests) — merged into `main`.
- [x] **Cross-Repo Roadmap Rethink (Dec 2026):** Audited all 8 `ROADMAP.md` files against implemented code and compressed Era 1 from 10 tasks to a lean 4-step critical path by reusing `pithos pack`, `pw-mcp-amazon` (ScaleSerp), and a zero-ban-risk local HTML KDP Launch Sheet.

---

## Stage 1 (NOW): Lean 4-Step Critical Path to Book #1 (`Kiln -> Pithos -> KDP`)

Work strictly in order, one task at a time (WIP = 1).

- [x] **1.1 — Kiln Phase 4 Closeout (Manifest Sync + Real-Binary Smoke Test)** _(Merged: `kiln` PR `#48`)_
  - **Replaces:** `kiln` Tasks `4.2`, `4.3`, `4.4` (`kiln forge` & mock integration test are already ~85% implemented in `main` via PR `#43`).
  - **Deliverables:** Read Pithos `manifest.json` milestones, artifact paths, and accumulated cost back into `foundry.json` so resumed `kiln forge` runs skip already-completed `brew`/`assemble` stages too; verify end-to-end with a real-binary smoke test against `pw-mcp-pithos` + `pithos --headless --dry-run`; reconcile `kiln/ROADMAP.md`.

- [x] **1.2 — Metadata + Pack (`powerword` + `kiln`, sequential)** _(Merged: `powerword` PR `#213`, `kiln` PR `#49`)_
  - **Replaces:** `kiln` Tasks `5.2` & `5.3` (reuses existing `pithos pack` + `pw-mcp-pdfcheck` instead of rewriting a `pdfinfo` zipper in Kiln).
  - **Deliverables:**
    - `powerword`: Expose `pithos_pack` tool in `cmd/pw-mcp-pithos` wrapping `pithos pack`.
    - `kiln`: Implement `internal/deploy` KDP metadata generator (`pw-mcp-seo` -> `metadata.json` + Foundry state) and packager (invoking `pithos_pack` via `pw-mcp-pithos` and bundling `metadata.json` alongside the verified print-ready archive).

- [x] **1.3 — `kiln deploy` + Local Interactive HTML KDP Launch Sheet (`kiln`)** _(Merged: `kiln` PR `#50`)_
  - **Replaces:** `kiln` Tasks `5.1`, `5.4`, `5.5` (replaces ToS-risky headless `chromedp` automation with a human-gated local HTML launch sheet).
  - **Deliverables:** Entity formation checklist (`instantiate-checklist.md`) + `--entity-confirmed` gate; self-contained local `kdp-launch.html` with 1-click Copy buttons for Title, Subtitle, Description, all 7 KDP Keywords, BISAC categories, and clickable paths to `interior.pdf` & `cover.pdf`; wire `kiln deploy <book-id> --entity-confirmed` to run metadata + pack + open `kdp-launch.html` and KDP paperback setup, prompt for confirmation, and mark Foundry status `deployed`.

- [x] **1.4 — `kiln monitor` via `pw-mcp-amazon` (`powerword` + `kiln`, sequential)** _(Merged: `powerword` PR `#215`, `kiln` PR `#52`)_
  - **Replaces:** `kiln` Task `5.6` (uses Rainforest API `type=product` instead of brittle Amazon HTML scraping).
  - **Deliverables:**
    - `powerword`: Add `get_product_bsr` tool to `cmd/pw-mcp-amazon` using Rainforest API `type=product`.
    - `kiln`: Wire `kiln monitor <book-id> --asin <ASIN>` to record Best Seller Rank observations in `foundry.json` for Anxiety Index calibration.

- [ ] **1.5 — Era 1 Gate: Ship Book #1 End-to-End**
  - **Prep:** Optionally wire existing `pw-mcp-*` binaries into local agent MCP config for interactive scouting and cover/manuscript review.
  - **Goal:** Run `kiln scout -> validate -> forge -> deploy -> monitor` on Book #1 and prove the full commercial loop on a real KDP listing before unfreezing Stage 2 or Tier 2 repos.

---

## Stage 2 (DEFERRED UNTIL BOOK #1 SHIPS): Hardening & Taskfile Rollout

- [ ] **2.1 — `kiln` Task 3.20 (OS Keychain Secrets) & Task 4.5 (Lighthouse Audit Sync)**
  - **Plans:** `kiln/plans/phase_3/task_3_20_secrets_management.md`, `kiln/plans/phase_4/task_4_5_lighthouse_audit_sync.md`
  - **Note:** `.env` auto-loading and local `audit.jsonl` already work for Era 1; land these right after Book #1 ships.

- [ ] **2.2 — Taskfile Rollout (`.github` Phase 2 Completion)**
  - **Step A:** `.github` Task 2.5 — Shared Python Taskfile (`plans/phase_2/task_2_5_shared_python_taskfile.md`).
  - **Step B:** Migrate `kiln` (pilot) and `powerword` (Task 5.14) to the shared Go Taskfile + Makefile shim using `.github@v0.5.1`.
  - **Step C:** Roll out `Taskfile.yml` to `pithos` and `lighthouse` (and Tier 2 repos when unfrozen).

- [ ] **2.3 — `kiln scout` Signal Quality & Noise-Filtering Upgrades (`kiln` + `powerword`)**
  - **Why:** First live Book #1 scouting audit surfaced zero-completion volume inflation, non-book merchandise noise (`alias=aps`), flat competition scores when `POWERWORD_AMAZON_API_KEY` is unset, and unredacted `api_key` in `pw-mcp-trends` transport errors.
  - **Deliverables:**
    - `kiln`: Switch Amazon Autocomplete default for the `book` segment from `alias=aps` to `alias=stripbooks` (optional secondary gift-demand pass), gate `Volume` score on actual completion count so zero-hit seeds don't get `+0.40`, add a free book-catalog competition/parody-gap check (Open Library / Google Books API), and add multi-seed batch mode + optional `--imprint-fit` LLM filter.
    - `powerword`: Redact `api_key` query parameters from `pw-mcp-trends` error messages (matching `pw-mcp-amazon` and `pw-mcp-imagegen`).

---

## Stage 3 (FROZEN — ERA 2+): Supporting Factories & Selective Modernization

Do not start until Books #1–#3 ship and Anxiety Index calibration data is collected:

- [ ] **3.1 — `pithos` Image Modernization:** Replace GCS public-read `--cref` bucket plumbing with direct inline reference-image payloads to modern multimodal image APIs; skip Phase 8 (long-form novels) & Phase 9 (`wish` SSH).
- [ ] **3.2 — `lighthouse` Maintenance Mode:** Already feature-complete for Era 1–2 on DuckDB; add only `2.13` (graceful queue flush) when deploying to a persistent host.
- [ ] **3.3 — `aeolian` Media Evaluation:** Keep frozen; A/B test existing FluidSynth + Ken Burns against modern generative audio/video APIs before investing in Phase 3 Go plumbing.
- [ ] **3.4 — `daedalus` (Live / Frozen):** Revisit scope after Era 1 ships (kept live in Tier 2; focus remains strictly on Era 1 until Book #1 ships).

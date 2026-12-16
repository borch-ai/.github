# Borch-AI Shipping Punchlist

This is the single versioned execution tracker across the **borch-ai** organization. Per `kiln/STRATEGY.md`, **Era 1** has one objective: prove the automated publishing loop (`Kiln -> Pithos -> KDP`) by shipping 3 books end-to-end and calibrating the Anxiety Index.

## Operating Guardrails

- **Strict WIP Limit:** 1 active task at a time (at most 2 open PRs org-wide). Do not start Task N+1 until Task N is merged to `main` and local clones are back on `main`.
- **Repository Tiers:**
  - **Tier 1 (Active — Era 1 Critical Path):** `kiln`, `pithos`, `powerword`, `lighthouse`, `.github`, `kiln-validate-pages`.
  - **Tier 2 (Frozen until Book #1 ships):** `aeolian`, `daedalus`, `lamplighter` (Dependabot set to grouped monthly updates).
  - **Tier 3 (Non-Core / Archived):** `inkling` and `clout-chaser` (personal tools; non-core), `empty-boi` (archived).
- **Just-in-Time Planning:** Keep per-repo `ROADMAP.md` as a phase overview; do not author detailed `plans/*.md` specs more than 1 task ahead.
- **Copilot Review Cap:** Maximum 2 review rounds per PR; fix real bugs/security issues, log nits as follow-ups, and ship.
- **Weekly 15-Minute Friday Hygiene Sweep:** Merge grouped weekly Dependabot PRs, verify open PRs org-wide are 0–2, and confirm all local clones are on clean `main`.

---

## Completed Foundation (Dec 2026 Recovery & Org Reset)

- [x] **Org Governance Reset:** Set solo-operator ruleset (`required_approving_review_count: 0`), enabled `delete_branch_on_merge` and `allow_auto_merge` org-wide, fixed stale `Analyze (Go) / CodeQL Analysis` check context in `powerword`, archived `empty-boi`, and pruned 52 merged remote branches.
- [x] **CI & Dependabot Standardization:** Released `.github` `v0.5.1` (Tasks 2.3 & 2.4 merged), pinned Tier 1 & Go Tier 2 repos to `v0.5.1`, bumped Go toolchain to `1.26.12` + `golang.org/x/net@v0.64.0` to clear `GO-2026-*` CVEs, switched active repos to weekly grouped Dependabot and frozen repos to monthly grouped Dependabot, and cleared the 44-PR Dependabot backlog.
- [x] **Stalled Human PRs Cleared:**
  - `.github`: PR `#42` (Task 2.3 Makefile shim & migration guide), PR `#43` (Task 2.4 Task-aware Go CI workflows), PR `#45` (GitHub Actions group update) — merged into `main`.
  - `powerword`: PR `#196` (Task 5.13 `powerword doctor`), PR `#197` (Dependabot rollup), PR `#200` (MCP transport & payload bounds), PR `#211` (Go 1.26.12 / CVE / shellcheck / Dependabot hygiene) — merged into `main`.
  - `kiln`: PR `#36` (Task 3.10 `kiln doctor`), PR `#40` (Task 3.16 `kiln validate` E2E test), PR `#45` (Task 3.19 `pw-mcp-amazon` competition signal), PR `#43` (Task 4.1 `pw-mcp-pithos` client integration), PR `#46` (Dependabot & ROADMAP reconciliation) — merged into `main`.
  - `pithos`: PR `#114` (Task 5.47 `pithos cache`), PR `#129` (Go 1.26.12 / deps / workflow pin / weekly Dependabot) — merged into `main`.
  - `lighthouse`: PR `#24` (Task 2.12 self-telemetry) — merged into `main`.
  - `daedalus`: PR `#7` (Task 1.5 duplication heuristics), PR `#11` (freeze-mode monthly Dependabot & Go 1.26.12) — merged into `main`.
  - `aeolian`: PR `#42` (freeze-mode monthly Dependabot & Go 1.26.12) — merged into `main`.
  - `lamplighter`: PR `#133` (Task 2.23 E2E QR tunnel test), PR `#162` (freeze-mode monthly Dependabot) — merged into `main`.
  - `inkling`: PR `#9` (Hypothesis property tests) — merged into `main`.

---

## Stage 1 (NOW): Ship Era 1 Critical Path (`Kiln -> Pithos -> KDP`)

Work strictly in order, one task at a time.

### 1A. Wire Kiln Phase 4 (Forge Bridge to Pithos)

- [ ] **1.1 — `kiln` Tasks 4.2 & 4.3: Foundry <-> Pithos Manifest Sync & `kiln forge` Command**
  - **Plans:** `kiln/plans/phase_4/task_4_2_mcp_manifest_sync.md`, `kiln/plans/phase_4/task_4_3_forge_command.md`
  - **Deliverables:** Sync `foundry.json` book state with Pithos `manifest.json` milestones and wire the end-to-end `kiln forge <book-id>` command.

- [ ] **1.2 — `kiln` Task 4.4: Kiln <-> Pithos Forge Integration Test**
  - **Plan:** `kiln/plans/phase_4/task_4_4_forge_integration_test.md`
  - **Deliverables:** End-to-end `//go:build integration` test verifying `validated -> forging -> forged` transition via `pw-mcp-pithos`.

### 1B. Wire Kiln Phase 5 (Deploy to KDP & Monitor BSR)

- [ ] **1.3 — `kiln` Task 5.1: Entity Formation Checklist Generator**
  - **Plan:** `kiln/plans/phase_5/task_5_1_entity_checklist.md`
  - **Deliverables:** Generate `instantiate-checklist.md` and gate `kiln deploy` behind `--entity-confirmed`.

- [ ] **1.4 — `kiln` Task 5.2: KDP Metadata Generator (`pw-mcp-seo`)**
  - **Plan:** `kiln/plans/phase_5/task_5_2_kdp_metadata.md`
  - **Deliverables:** Invoke `pw-mcp-seo` to generate optimized listing title, 7 KDP search keywords, and description copy; persist in Foundry state.

- [ ] **1.5 — `kiln` Task 5.3: Asset Packager**
  - **Plan:** `kiln/plans/phase_5/task_5_3_asset_packager.md`
  - **Deliverables:** Package verified interior PDF, cover PDF, and KDP metadata into a release archive (coordinating with `pithos pack`).

- [ ] **1.6 — `kiln` Tasks 5.4 & 5.5: KDP Headless Upload & `kiln deploy` Command**
  - **Plans:** `kiln/plans/phase_5/task_5_4_kdp_upload.md`, `kiln/plans/phase_5/task_5_5_deploy_command.md`
  - **Deliverables:** Wire entity gate + metadata + packager + uploader into `kiln deploy <book-id>`, transitioning status to `deployed`.

- [ ] **1.7 — `kiln` Task 5.6: Post-Deploy BSR Monitoring (`kiln monitor`)**
  - **Plan:** `kiln/plans/phase_5/task_5_6_bsr_monitoring.md`
  - **Deliverables:** Implement `kiln monitor <book-id>` to record Amazon Best Seller Rank observations in `foundry.json` for Anxiety Index calibration.

### 1C. Era 1 Gate

- [ ] **1.8 — Ship Book #1 End-to-End (`kiln scout -> validate -> forge -> deploy`)**
  - **Goal:** Prove the full commercial loop on a real KDP listing before unfreezing Stage 2 or Tier 2 repos.

---

## Stage 2 (DEFERRED UNTIL BOOK #1 SHIPS): Hardening & Taskfile Rollout

- [ ] **2.1 — `kiln` Task 3.20 (OS Keychain Secrets) & Task 4.5 (Lighthouse Audit Sync)**
  - **Plans:** `kiln/plans/phase_3/task_3_20_secrets_management.md`, `kiln/plans/phase_4/task_4_5_lighthouse_audit_sync.md`
  - **Note:** `.env` auto-loading and local `audit.jsonl` already work for Era 1; land these right after Book #1 ships.

- [ ] **2.2 — Taskfile Rollout (`.github` Phase 2 Completion)**
  - **Step A:** `.github` Task 2.5 — Shared Python Taskfile (`plans/phase_2/task_2_5_shared_python_taskfile.md`).
  - **Step B:** Migrate `kiln` (pilot) and `powerword` (Task 5.14) to the shared Go Taskfile + Makefile shim using `.github@v0.5.1`.
  - **Step C:** Roll out `Taskfile.yml` to `pithos` and `lighthouse` (and Tier 2 repos when unfrozen).

---

## Stage 3 (FROZEN — ERA 2+): Supporting Factories & Observability Polish

Do not start until Books #1–#3 ship and Anxiety Index calibration data is collected:

- [ ] **3.1 — `pithos` Phase 5 & 6 Closeout:** Tasks 5.48 (`pithos telemetry`) & 6.4 (interactive LLM stanza refinement).
- [ ] **3.2 — `lighthouse` Phase 2/3:** Tasks 2.13 (queue resiliency), 3.1 (BigQuery store driver), 3.5 (stack telemetry verification).
- [ ] **3.3 — `aeolian` Phase 3 Readiness:** Tasks 3.5, 3.8, 3.9, 3.11.
- [ ] **3.4 — `daedalus` Phase 1 Completion:** Tasks 1.1, 1.2, 1.7, 1.8, 1.9 (`daedalus scan` end-to-end).

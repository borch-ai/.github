# Borch-AI Shipping Punchlist

This is the single versioned execution tracker across the **borch-ai** organization. Per `kiln/STRATEGY.md`, **Era 1** has one objective: prove the automated publishing loop (`Kiln -> Pithos -> KDP`) by shipping 3 books end-to-end and calibrating the Anxiety Index.

## Operating Guardrails

- **Strict WIP Limit:** 1 active task at a time (at most 2 open PRs org-wide). Do not start Task N+1 until Task N is merged to `main` and local clones are back on `main`.
- **Repository Tiers:**
  - **Tier 1 (Active — Era 1 Critical Path):** `kiln`, `pithos`, `powerword`, `lighthouse`, `.github`, `kiln-validate-pages`.
  - **Tier 2 (Frozen until Book #1 ships — kept live, not archived):** `aeolian`, `daedalus`, `lamplighter` (Dependabot set to grouped monthly updates; `lamplighter` decoupled from publishing critical path).
  - **Tier 3 (Non-Core / Archived):** `inkling`, `trains`, and `clout-chaser` (personal tools; non-core), `empty-boi` (archived).
- **Publishing Cadence & Feedback Loop:** Cap KDP book releases at **≤3 books/year (~1/quarter)** to protect KDP account health, keep imprint quality high, and leave 30–90 days of real post-launch signal between releases. Run more cheap scouts and Fake Door validation tests (target 6–10/year) for demand sample size, and only forge the top 3 winners.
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

- [ ] **1.5 — Era 1 Gate: Ship Book #1 End-to-End** _(In Proof — Submitted to KDP 2026-12-20; physical proof ordered)_
  - **Done:** Full `Kiln -> Pithos -> Powerword -> KDP` pipeline executed on Book #1; interior/cover uploaded to KDP and physical proof copy requested.
  - **Notes for Future Us (Closeout Checklist when Physical Proof Arrives):**
    - [ ] **Physical Proof Inspection:** Check trim/bleed, spine alignment, cover wrap & barcode placement, verso/page margins, font legibility, and print contrast/saturation (tweak & re-upload if print differs from PDF preview).
    - [ ] **Go Live on KDP:** Click Publish once the physical proof passes inspection.
    - [ ] **Close Telemetry Loop:** Confirm Book #1 is marked `deployed` in `foundry.json` with its live ASIN, run `kiln monitor <book-id> --asin <ASIN>` to log the first real BSR observation, and note all-in API cost (target `< $200`) and human hours (target `< 5 hrs`) for Era 1 calibration.
    - [ ] **Book #2 & #3 Carry-Over:** Reference open issues surfaced during Book #1 (`powerword#224` BISAC/grounding, `pithos#140` interactive localhost preview, `pithos#137` character-first art direction & VLM QC) alongside Stage `2.1` before forging Book #2.
  - **Gate Note:** Because the end-to-end pipeline is proven through KDP submission, **Stage 2 is now unlocked** while awaiting the physical proof. Because Era 1 books are intentionally spaced at **≤3/year (~1/quarter)**, **Stage 3 / selective Era 2 work** is decoupled from waiting a full 12 months for Book #3 and unlocks once Book #1 is live with **30–60 days of real BSR/sales telemetry** (keeping strict `WIP = 1`).

### Paid Validation & Multi-Provider Ad-Tech Rollout Sequence

Execute strictly in waves so each provider is measured on clean, apples-to-apples **cost per Lighthouse waitlist signup** (`spend / waitlist signups` by `utm_source`) instead of diluted micro-budgets or noisy ad-platform CTR:

- [ ] **Wave 1 (NOW — Channel #1: Reddit Ads, `u/sinopepress`):**
  - Complete Reddit Ads Manager onboarding under `u/sinopepress` (dedicated brand handle + Sinope Press avatar) and ship the imprint/privacy disclosure footer on `kiln validate` Fake Door pages.
  - Run the first **$20–$25 lifetime / 72h** Traffic campaign on `radon` (_Goodnight Everyone_) targeting 2–4 anxiety-matched subreddits with `utm_source=reddit_ads`, and record baseline cost-per-waitlist-signup in Lighthouse (`https://lh.sinopepress.com`).
- [ ] **Wave 2 (NEXT — Channel #2 Head-to-Head Bakeoff: Meta Ads):**
  - Stand up a Meta Business Suite / Ads Manager account (Instagram + Facebook) for Sinope Press once Wave 1 has baseline delivery data.
  - Run a parallel **$20–$25 lifetime / 72h** Traffic test on IG/FB feeds using the identical mock cover and headline with `utm_source=meta_ads` _(never split a single $20 budget across channels)_.
  - Compare `spend / Lighthouse waitlist signups` and on-page conversion rate across `reddit_ads` vs. `meta_ads` over 1–2 books, then standardize on the winning provider for the remaining Era 1 Fake Door scouts (6–10/year).
- [ ] **Wave 3 (POST-BOOK #1 LIVE — Retail & 3rd-Party Ad-Tech Expansion):**
  - **Amazon Ads (Sponsored Products):** Open an Amazon Ads account once Book #1 (_If You Give a Human a Phone at Midnight_) is live on KDP with a verified ASIN to drive post-launch sales velocity _(separate from pre-launch Fake Doors)_.
  - **3rd-Party Ad Providers (Stage 3 / Era 2+):** Once 2–3 books have real BSR + waitlist unit economics, expand selectively onto 3rd-party channels (e.g., Pinterest Ads for gift discovery, TikTok/YouTube Shorts for visual/video creatives, BookBub / book-newsletter & display networks) and evaluate API-driven campaign automation + per-`utm_source` ROI reporting (`kiln` Task `6.4` / Stage `3.6`).

---

## Stage 2 (ACTIVE — UNLOCKED WHILE BOOK #1 IS IN PROOF): Signal Quality, Hardening & Multi-Agent Readiness

Ordered by ROI for shipping Books #2–#3 and unblocking platform hygiene cleanly (still WIP = 1):

- [ ] **2.1 — `kiln scout` Signal Quality, Longitudinal Trend Aggregation & Noise Filtering (`kiln` + `powerword`)**
  - **Why first:** Directly improves Book #2–#3 niche selection under the ≤3 books/year cadence (separating durable 8–12 week anxieties from short-lived spikes and folding real Book #1 results into Book #2) and fixes a live credential-hygiene bug (unredacted `api_key` in `pw-mcp-trends` transport errors).
  - **Deliverables:**
    - `kiln`: Switch Amazon Autocomplete default for the `book` segment from `alias=aps` to `alias=stripbooks` (optional secondary gift-demand pass), gate `Volume` score on actual completion count so zero-hit seeds don't get `+0.40`, add a free book-catalog competition/parody-gap check (Open Library / Google Books API), and add multi-seed batch mode + optional `--imprint-fit` LLM filter.
    - `kiln`: Add lightweight longitudinal trend aggregation (append-only periodic `kiln scout` snapshots over an 8–12 week watchlist, e.g., via weekly cron) and a 30/60-day Book Retro loop folding `kiln monitor` BSR history, KDP sales/reviews, and actual cost/time into the next book's seed list and niche rubric.
    - `powerword`: Redact `api_key` query parameters from `pw-mcp-trends` error messages (matching `pw-mcp-amazon` and `pw-mcp-imagegen`).

- [ ] **2.2 — `kiln` Task 3.20 (OS Keychain Secrets) & Task 4.5 (Lighthouse Audit Sync)**
  - **Plans:** `kiln/plans/phase_3/task_3_20_secrets_management.md`, `kiln/plans/phase_4/task_4_5_lighthouse_audit_sync.md`
  - **Note:** `.env` auto-loading and local `audit.jsonl` already work for Era 1; land these right after `2.1` to harden secrets and telemetry before scaling book volume.

- [ ] **2.3 — Taskfile Rollout (`.github` Phase 2 Completion)**
  - **Why before MCP pilot:** Finalizing the shared Go & Python Taskfiles first lets any new MCP server repo start on the org build contract on day 1 instead of migrating twice.
  - **Step A:** `.github` Task 2.5 — Shared Python Taskfile (`plans/phase_2/task_2_5_shared_python_taskfile.md`).
  - **Step B:** Migrate `kiln` (pilot) and `powerword` (Task 5.14) to the shared Go Taskfile + Makefile shim using `.github@v0.5.1`.
  - **Step C:** Roll out `Taskfile.yml` to `pithos` and `lighthouse` (and Tier 2 repos when unfrozen).

- [ ] **2.4 — `powerword` MCP Extraction Pilot (Non-Critical Server Validation)**
  - **Why:** Validate the standalone MCP extraction pattern, GitHub layout, CI template, and 12-factor env-var config contract on a zero-consumer server before committing to a full `powerword` split—with zero blast radius on `pithos` or `kiln`.
  - **Deliverables:**
    - Decide target GitHub layout: multi-module `borch-ai/mcp-servers` repo (recommended for Go) vs. individual `borch-ai/mcp-*` repos under `borch-ai`.
    - Extract **`pw-mcp-epub`** (zero config, zero downstream consumers) as the minimal pilot; validate standalone CI, `go install`, and agent-loop stdio registration.
    - _(Optional stretch if pilot succeeds smoothly)_ Extract **`pw-mcp-db`** next—also zero downstream consumers, and immediately drops DuckDB (`CGO_ENABLED=1`), Postgres, MySQL, SQLite, and BigQuery from `powerword/go.mod`.

- [ ] **2.5 — Version `macos-computer-use` MCP Server**
  - **Why after `2.4`:** Currently lives unversioned as a local global Antigravity plugin (`~/.gemini/config/plugins/macos-computer-use`). Waiting for `2.4` lets us place it directly into the proven MCP home (or fall back to `powerword/plugins/macos-computer-use/` outside `go.mod` if the pilot decides against splitting) so we don't move it twice.
  - **Deliverables:**
    - Move `~/.gemini/config/plugins/macos-computer-use` (zero-dep Python MCP server, Swift helper `macos_cu_helper.swift`, and skill) into the chosen versioned home with a macOS-only build/install target (plus optional `open_file` tool support).
    - Symlink/install it into `~/.gemini/config/plugins/macos-computer-use` for Antigravity and document optional macOS stdio MCP registration in `powerword.example.toml` / docs so both hosts share one versioned source of truth.

- [ ] **2.6 — Org-Wide Multi-Turn PR Review Loop Plugin (`borch-ai/.github` / `powerword`)**
  - **Why:** `trains` has a battle-tested multi-turn Copilot PR adjudication loop (`scripts/pr_review.py` + `pr-review-loop` skill + `Stop` hook), while `inkling` already drifted 162 lines behind via copy-paste, `pithos` is stuck on an old manual v1 prompt, and the rest of the org lacks it.
  - **Deliverables:**
    - Package the pure-stdlib `pr_review.py`, `pr-review-loop/SKILL.md`, and `Stop` hook as a single versioned global Antigravity plugin (avoiding per-repo copy-paste and working cleanly across Go, Python, and JS repos as well as multi-repo workspaces).
    - Generalize `TRAINS_*` env vars/markers to `BORCH_PR_*`, add `--dir <repo-path>` support for multi-repo workspaces, and auto-detect local validation gates (`task all` vs. `make all`).
    - Ensure the `Copilot Auto Review` ruleset in `.github/rulesets/` and one uniform merge-gate policy (`required_approving_review_count: 0` + Copilot auto-review + required thread resolution, or explicitly documented exceptions such as `trains`) are applied across active repos, add `.github/copilot-instructions.md` to Tier 1 repos (`kiln`, `pithos`, `powerword`, `lighthouse`), and prune stale per-repo review-loop copies from `trains`, `inkling`, and `pithos`.
    - _(Optional Phase 2)_ Port `pr_review.py` into a `powerword pr-review` Go subcommand (`wait|threads|resolve|ack|gate|reset`) with a thin plugin wrapper so non-Antigravity agents and raw terminals share the identical binary.

- [ ] **2.7 — Multi-Agent Repo Contract (`AGENTS.md`) & GitHub Issues/Project Task Queue (`borch-ai`)**
  - **Why:** Once multiple agents work across repos concurrently in Stage 2+, editing a single `PUNCHLIST.md` creates checkbox-PR ceremony and merge contention, while Tier 1 repos still mix `GEMINI.md` / `Makefile` with newer `AGENTS.md` / `Taskfile.yml` conventions.
  - **Deliverables:**
    - Standardize `AGENTS.md` across Tier 1 repos (`kiln`, `pithos`, `powerword`, `lighthouse`) so every agent sees one uniform repo contract (build/test gate via `task all`, architecture boundaries, and guardrails).
    - Stand up a single `borch-ai` Org GitHub Project backed by repo-scoped GitHub Issues (`Stage` field: `Era 1` / `Stage 2` / `Stage 3`, plus a lightweight issue template with Goal, Acceptance Criteria, and Validation Command) so agents can claim isolated tasks and auto-close them via `Closes #N`.
    - Slim `PUNCHLIST.md` into durable org operating policy & architecture guardrails once the live task queue moves to Issues + Project _(optionally adding a scheduled action to emit a read-only markdown snapshot for offline agent lookup)_.

---

## Stage 3 (FROZEN — ERA 2+): Supporting Factories & Selective Modernization

Decoupled from the quarterly book cadence: do not start until Book #1 is live with 30–60 days of real BSR/sales telemetry and Stage 2 priorities are clear (keep `WIP = 1`):

- [ ] **3.1 — `pithos` Image Modernization:** Replace GCS public-read `--cref` bucket plumbing with direct inline reference-image payloads to modern multimodal image APIs; skip Phase 8 (long-form novels) & Phase 9 (`wish` SSH). _(Bonus: likely removes `pithos`'s runtime dependency on `pw-mcp-cloud`.)_
- [ ] **3.2 — `lighthouse` Maintenance Mode:** Already feature-complete for Era 1–2 on DuckDB; add only `2.13` (graceful queue flush) when deploying to a persistent host.
- [ ] **3.3 — `aeolian` Media Evaluation:** Keep frozen; A/B test existing FluidSynth + Ken Burns against modern generative audio/video APIs before investing in Phase 3 Go plumbing.
- [ ] **3.4 — `daedalus` (Live / Frozen):** Revisit scope once Book #1 telemetry is in (kept live in Tier 2).
- [ ] **3.6 — 3rd-Party Ad-Tech & Programmatic Validation Expansion:** After Wave 1 (Reddit Ads) and Wave 2 (Meta Ads) establish baseline Fake Door unit economics and Book #1 has 30–60 days of KDP + Amazon Ads telemetry, onboard 3rd-party ad networks (Pinterest Ads, TikTok/YouTube Shorts, BookBub/newsletter/display networks) and evaluate API-driven `ValidatorBackend` automation + per-`utm_source` ROI reporting in `kiln` / `lighthouse`.

### Powerword — Deferred MCP Server Extraction Punchlist (`3.5`)

Executes only after the `2.4` pilot proves the pattern and Book #1 is live with initial post-launch telemetry.

- **Stays permanently in `powerword`:** `cmd/powerword` CLI/agent loop, shared `pkg/{llm,telemetry,gitutil,config}`, and core dev-loop MCP tools (`fs`, `git`, `shell`, `critic`, `linter`, `coverage`, `telemetry`, `memory`).
- **Standard per-server cutover gate:**
  1. Replace `pkg/config` import with a tiny local env-var/flag `Config` struct (accepting clean canonical env vars with `POWERWORD_*` fallback); replace any `pkg/llm` retry-only imports with a small local retry helper.
  2. Stand up server in target MCP repo with standalone CI and `go install` verification.
  3. Update downstream consumers (`.pithos.toml`, `.kiln.toml`, and sibling integration tests) to resolve the extracted binary from `$PATH` or the new repo and confirm downstream tests pass.
  4. Remove extracted `cmd/pw-mcp-*` & `internal/plugins/*` from `powerword`, prune `Makefile` and `pkg/config/config.go`, run `go mod tidy`, and verify `make all` (≥91% coverage).
- **Wave 1 — Zero-consumer servers (no `pithos`/`kiln` impact):**
  - [ ] `pw-mcp-epub` _(covered by `2.4` pilot)_
  - [ ] `pw-mcp-db` _(removes DuckDB/CGO, Postgres, MySQL, SQLite, BigQuery from `powerword/go.mod`)_
  - [ ] `pw-mcp-gdoc` _(removes Google Docs OAuth/API deps)_
  - [ ] `pw-mcp-youtube` _(removes YouTube API deps)_
- **Wave 2 — Downstream-used standalone servers (cutover-gated on `pithos` / `kiln`):**
  - [ ] `pw-mcp-amazon` _(consumer: `kiln`)_
  - [ ] `pw-mcp-trends` _(consumer: `kiln`)_
  - [ ] `pw-mcp-cloud` _(consumer: `pithos`; may become unused after `3.1` — removes AWS SDK v2 + GCS)_
  - [ ] `pw-mcp-pdfcheck` _(consumer: `pithos`)_
  - [ ] `pw-mcp-kdp-math` _(consumer: `pithos`)_
  - [ ] `pw-mcp-pithos` _(consumer: `kiln`; consider relocating directly into `borch-ai/pithos`)_
- **Wave 3 — LLM & cross-linked servers (last):**
  - [ ] `pw-mcp-seo` _(consumers: `pithos`, `kiln`; decouple `pkg/llm` via MCP sampling or post-slim lightweight client)_
  - [ ] `pw-mcp-typst` _(consumer: `pithos`; decouple single `kdpmath.CalculateGeometry` call via explicit cover dimensions or shared `pkg/kdpmath`)_
  - [ ] `pw-mcp-imagegen` + `pw-mcp-viral` _(consumers: `pithos`, `kiln`, `aeolian`; untangle `VeoBackend` ownership and drop `pkg/llm` retry-only import)_

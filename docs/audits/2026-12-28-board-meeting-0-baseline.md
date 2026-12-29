# Borch-AI Board Meeting #0 — Year-End 2026 Baseline Audit (2026-12-28)

| Field | Value |
| :--- | :--- |
| **Status** | Active |
| **Date** | 2026-12-28 |
| **Scope / Tools Covered** | All 12 `borch-ai` local/org repositories (30-day window `2026-11-28` to `2026-12-28`), `Borch-AI Roadmap` (Project #4), open org PRs |
| **Baseline Gate** | Overall Health: **YELLOW-RED** (Strong engineering execution; **RED** on Axe-vs-Wood 80.3%, open PR WIP 12, and $0 external revenue) |
| **Related Issues / PRs** | `borch-ai/.github#85`, `borch-ai/.github#86`, `borch-ai/.github#87`, `borch-ai/kiln#73`, `borch-ai/kiln#74` |

---

## Executive Summary & Scorecard

This baseline audit inaugurates Borch-AI's formal Supervisory Board cadence ahead of **Q1 2027 (starting 2027-01-01)** and the **Q3 2027 Tightening Gate (2027-09-26)**.

| # | Board Metric | Year-End 2026 Baseline | Status | Threshold |
| :--- | :--- | :--- | :---: | :--- |
| **1** | **Cash & Rung 1 Progress** | ~$300/mo burn vs. **$0/mo revenue** (0% of Rung 1) | **YELLOW** | Baseline month; must show real external transactions in Q1 2027 |
| **2** | **Axe-vs-Wood Ratio (30d)** | **80.3% Axe (110)** vs. **19.7% Wood (27)** on 137 substantive company commits _(67.5% Axe even including 26 automated deploy/teardown commits)_ | **RED** | Target ≤ 50% Axe |
| **3** | **Days Since External Contact** | **5 days** (`sinopepress.com/radon/` page upgraded Dec 23), **but 0 real external visitors/waitlist signups recorded** | **YELLOW** | Target ≤ 14 days _with real stranger signal_ |
| **4** | **WIP & Org Hygiene** | **12 open PRs org-wide** (3 non-Dependabot Tier 1 PRs + 5 Dependabot + 4 Tier 3 `trains`); **68 open Project #4 items** (60 Backlog) | **RED** | Target ≤ 2 open Tier 1/2 PRs; `WIP = 1` |
| **5** | **Experiment Signal** | Phase 0 live attribution passed Dec 24; **Wave 1 Reddit Ads (`kiln#74`) sitting unlaunched**; Book #1 (`kiln#73`) pulled back for rebuild | **RED** | Ship & measure before building next factory |

---

## Baseline Verification Snapshot (Reproducible Evidence)

### 1. 30-Day Commit Breakdown (`2026-11-28` to `2026-12-28`, non-merge commits, excluding duplicate `powerword-scry` clone)

| Repository | Tier | Total Commits | Wood (Substantive) | Wood (Auto Deploy/Teardown Bot) | Axe (Internal / Infra / Prep) | Tier 3 (Personal) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `.github` | Tier 1 | 23 | 0 | 0 | 23 | 0 |
| `kiln` | Tier 1 | 22 | 12 | 0 | 10 | 0 |
| `kiln-validate-pages` | Tier 1 | 38 | 10 | 26 | 2 | 0 |
| `pithos` | Tier 1 | 27 | 0 | 0 | 27 | 0 |
| `powerword` | Tier 1 | 23 | 0 | 0 | 23 | 0 |
| `lighthouse` | Tier 1 | 16 | 5 | 0 | 11 | 0 |
| `lamplighter` | Tier 2 (Frozen) | 10 | 0 | 0 | 10 | 0 |
| `aeolian` | Tier 2 (Frozen) | 2 | 0 | 0 | 2 | 0 |
| `daedalus` | Tier 2 (Frozen) | 1 | 0 | 0 | 1 | 0 |
| `model-eval-poc` | POC | 1 | 0 | 0 | 1 | 0 |
| `trains` | Tier 3 | 20 | 0 | 0 | 0 | 20 |
| `inkling` | Tier 3 | 1 | 0 | 0 | 0 | 1 |
| **Company Subtotal (Tier 1/2/POC)** | — | **163** | **27 (19.7% subst.)** | **26** | **110 (80.3% subst.)** | **—** |
| **Personal Subtotal (Tier 3)** | — | **21** | **—** | **—** | **—** | **21** |

_Methodology:_ `git log --since="2026-11-28" --no-merges` across `/Users/human/code/borch-ai/*` and `.github`. `powerword-scry` is excluded as a temporary working clone of `powerword` to avoid double-counting.

### 2. Open Pull Requests & Project #4 Snapshot (`2026-12-28`)

- **Open PRs (`gh search prs --owner borch-ai --state open`): 12 total**
  - **Tier 1 Active Feature/Fix PRs (3 — exceeds `≤ 2` guardrail):** `borch-ai/pithos#174`, `borch-ai/powerword#263` (`powerword scry`), `borch-ai/powerword#261` (`llm`).
  - **Dependabot PRs awaiting Friday Hygiene Sweep (5):** `lighthouse#59`, `kiln#84`, `powerword#265`, `powerword#264`, `.github#83`.
  - **Tier 3 Personal PRs (4):** `trains#54`, `trains#53`, `trains#51`, `trains#48`.
- **Project #4 (`Borch-AI Roadmap`): 68 open items**
  - `In Progress`: **1** (`kiln#73` — Book #1 closeout)
  - `In Review`: **2** (`powerword#235`, `pithos#169`)
  - `Ready`: **5** (`kiln#74`, `pithos#166`, `pithos#167`, `lamplighter#171`, `lamplighter#172`)
  - `Backlog`: **60** (including newly scoped `retort#1`–`#6`, `powerword#254`–`#260` LoRA/model router, and Taskfile migrations)

---

## The Three Hard Truths

### 1. CFO Lens — You Are Running an Enterprise CI Shop on a $0 Revenue Line

- **The Fact:** You are spending ~$300/month ($3,600/year annualized) plus dozens of hours of high-value engineering time, and **zero dollars have entered the company**. Meanwhile, the roadmap already has `model-eval-poc`, a FLUX LoRA pipeline (`pithos#173`, `powerword#260`), a Lamplighter v2 PWA (`lamplighter#171`–`#173`), and a 6-issue daily broadsheet/podcast engine (`retort#1`–`#6`).
- **The Hard Truth:** None of those new projects have a single validated dollar behind them yet. Worse, even if Book #1 sells modestly on KDP, **one dark-parody book will not get you near Rung 3 (salary replacement)**—you need fast, cheap market feedback _now_ so Q2 2027 experiments can test higher-leverage bets before the Q3 2027 Tightening Gate arrives.
- **CFO Mandate:** Reconcile your exact $300/month spend by category in `docs/governance/ledger.md` before Board Meeting #1 (2027-02-07), and do not add a single new paid subscription or cloud service until Book #1 is live on KDP and Wave 1 Ads (`$75`) have completed.

### 2. Skeptical Operator Lens — Caught Red-Handed Sharpening the Axe (80.3% Axe)

- **The Fact:** **80.3% of your substantive company commits** in the last 30 days went into internal plumbing—CI hardening, Taskfiles, Copilot review rules, `powerword scry`, `pithos` studio polish, and a `lamplighter` v2 reset (despite `PUNCHLIST.md` explicitly declaring `lamplighter` **Tier 2 Frozen until Book #1 ships**!).
- **The Hard Truth:** Book #1 completed an end-to-end run and had a physical proof ordered on **December 20**. Instead of shipping it and putting real traffic onto `sinopepress.com/radon/`, you pulled Book #1 back into a rebuild gated behind three more `pithos` features (`#169`, `#166`, `#167`) while also resetting `lamplighter` (`#174`), drafting `retort` (`#1`–`#6`), and opening 12 PRs across the org. That is textbook technologist avoidance of the scary moment where strangers judge the product.
- **Operator Mandate (`FREEZE`):**
  1. **HARD FREEZE** `lamplighter#171`–`#173` (move back out of `Ready` or keep untouched until `kiln#73` closes), `retort#1`–`#6`, `model-eval-poc`, and all Taskfile/MCP extraction work until Book #1 is live on KDP with a real ASIN.
  2. **Clear the PR Backlog** on Friday, Jan 1 / Jan 8: merge or close the 5 Dependabot PRs and finish/close the 3 open Tier 1 PRs (`pithos#174`, `powerword#263`, `powerword#261`) so org-wide open Tier 1/2 PRs return to `≤ 2`.

### 3. Market Voice Lens — Your Funnel Passed Smoke Test 4 Days Ago and Still Has Zero Strangers

- **The Fact:** On December 24, `sinopepress.com/radon/` and `Lighthouse v1.7.0` passed end-to-end attribution verification with zero console errors—and `GET /api/waitlist?book_id=radon` sits at **`count: 0`**.
- **The Hard Truth:** Every hour spent polishing `pithos` covers or `powerword` routers before turning on the **$75 Wave 1 Reddit Ads test (`kiln#74`)** is flying blind. You do not yet know if real strangers click your hook, read the Look Inside preview, or care enough to type an email address—let alone pay $12–$15 for a paperback.
- **Market Mandate:** Turn on **Wave 1 Reddit Ads (`kiln#74`, $75 / 5 days)** in the **first full week of January 2027**—do not wait for the Book #1 rebuild to finish. Let real strangers hit `sinopepress.com/radon/` while you finish Book #1's KDP upload.

---

## Board Directives for January 2027 (Review at Board Meeting #1 — 2027-02-07)

1. **Launch Wave 1 Reddit Ads (`borch-ai/kiln#74`) by 2027-01-10** and log real Lighthouse visitors, preview clicks, and waitlist signups in `docs/governance/ledger.md`.
2. **Ship Book #1 Live on KDP (`borch-ai/kiln#73`) by 2027-01-31** (verified ASIN + first `kiln monitor` BSR snapshot). Cap pre-launch `pithos` polish strictly to `pithos#169`, `#166`, `#167`—no new scope additions.
3. **Cut Axe Ratio Below 50% and Open Tier 1/2 PRs to `≤ 2`** by 2027-01-31: honor the Tier 2 freeze (`lamplighter`, `aeolian`, `daedalus`) and defer all `retort` / LoRA / Board automation coding (`#86`, `#87`) until Book #1 is live and Wave 1 data is in hand.

# Borch-AI Board of Directors Protocol & Ceremony Guide

| Field | Value |
| :--- | :--- |
| **Status** | Canonical |
| **Date / Last Updated** | 2026-12-28 |
| **Scope / Tools Covered** | `COMPANY.md`, `docs/governance/ledger.md`, `docs/audits/*-board-meeting-*.md`, `scripts/board_packet.py` (planned) |
| **Related Issues / PRs** | `borch-ai/.github#85`, `borch-ai/.github#86`, `borch-ai/.github#87`, `borch-ai/.github#73` |
| **Supersedes** | None (initial governance protocol) |

---

## 1. Purpose: Why an Automated Supervisory Board Exists

A solo technical founder backed by AI coding agents can ship enormous volumes of clean, well-tested internal infrastructure while making **$0** and talking to **zero** external users. Because enthusiasm for building makes objective self-critique nearly impossible, the Borch-AI Board of Directors Protocol exists to:

1. **Collect hard, uncomfortable signals automatically** that the founder naturally avoids consuming.
2. **Deliver blunt, anti-sycophantic feedback** through three distinct governance lenses.
3. **Enforce time-boxed corporate ceremonies** that force concrete `DOUBLE DOWN` / `HOLD` / `KILL` decisions before sunk-cost bias compounds.

---

## 2. The Five Mandatory Monthly Metrics

Every monthly Board Packet (`docs/audits/YYYY-MM-DD-board-meeting-N.md`) MUST report these five hard metrics with reproducible evidence:

| # | Metric | Source of Truth | Green | Yellow | Red Alert |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Cash & Rung 1 Progress** | `docs/governance/ledger.md` | Net revenue ≥ $300/mo (Rung 1 cleared) | Revenue > $0 and growing MoM; burn ≤ $350/mo | $0 revenue after Q1 2027, or burn > $400/mo without approval |
| **2** | **Axe-vs-Wood Ratio** | 30-day org `git log` / GitHub API (Tier 1/2 only, excl. automated deploy bot commits) | Axe ≤ 50% | Axe 51%–65% | Axe > 65% (or > 50% for 2 consecutive months) |
| **3** | **Days Since External Contact** | Live releases, KDP launches, ad waves, public site/tool updates, reader/user interactions | ≤ 14 days | 15–21 days | > 21 days |
| **4** | **WIP & Org Hygiene** | `gh search prs --owner borch-ai --state open` + Project #4 | ≤ 2 non-Dependabot Tier 1/2 PRs; `In Progress` ≤ 1 | 3–4 open PRs or stale item > 7 days | ≥ 5 open PRs, or frozen Tier 2/Stage 3 work bypassing Era 1 |
| **5** | **Experiment Signal & Verdicts** | Lighthouse stats, KDP BSR/sales, waitlist/user counts, `ledger.md` | Every active bet has fresh external data + verdict | Missing telemetry for 1 active bet | Zero external validation across all active bets for 30 days |

### Axe-vs-Wood Classification Rules (Transparent & Auditable)

To keep the ratio honest and prevent gaming:

- **Tier 3 Personal Repos (`trains`, `inkling`, `clout-chaser`)** are reported separately and excluded from the company Axe-vs-Wood denominator so hobby time is never disguised as company output (nor penalized as company axe-sharpening).
- **Automated Deploy/Teardown Bot Commits** (e.g., automated `Deploy landing page file ...` / `Teardown landing page file ...` commits in `kiln-validate-pages`) are reported alongside raw counts and excluded from the _substantive_ ratio so script noise does not artificially inflate Wood.
- **Wood (External Market & Customer Surface):**
  - Substantive public site, landing page, copy, and live funnel changes (`kiln-validate-pages` non-CI commits).
  - Direct launch, validation, ad attribution, waitlist capture, KDP deployment, and BSR monitoring changes (`kiln` `validate`/`deploy`/`monitor`; `lighthouse` UTM/waitlist/public tracker fixes).
  - Published books, public tool releases aimed at external users, public essays/demos, and direct customer-requested fixes.
- **Axe (Internal Tooling, Plumbing & Speculative Prep):**
  - CI/CD workflows, linters, Taskfile migrations, Dependabot bumps, Copilot review rules, governance/planning docs (`.github`, CI commits across repos).
  - Internal agent orchestration, model-routing experiments, MCP extractions, and studio/editor polish (`powerword`, `model-eval-poc`, internal `pithos` art-direction upgrades not strictly required to ship an active book).
  - Any work on frozen Tier 2 or Stage 3 repos (`lamplighter`, `aeolian`, `daedalus`, `retort`) prior to Era 1 closeout.

---

## 3. The Three Board Lenses & Anti-Sycophancy Charter

Every monthly Board Meeting MUST include a section titled **`## The Three Hard Truths`** written strictly from three lenses:

1. **The CFO (Cash, Unit Economics & Rung 3 Ceiling):**
   - Tracks cumulative cash deficit, monthly burn vs. the $300/mo Rung 1 floor, and unit cost per experiment.
   - Constantly asks: _Even if this experiment succeeds, can it realistically bridge toward Rung 2 (time recoupment) and Rung 3 (salary replacement), or is it a dead-end micro-hobby?_
2. **The Skeptical Operator (Axe vs. Wood & Scope Creep):**
   - Audits raw commits, open PRs, and Project #4 backlog inflation.
   - Calls out perfectionism, premature abstractions, rule-of-1 tooling, and "just one more refactor before launch" excuses by exact issue/PR number.
3. **The Market / Customer Voice (External Signal vs. Founder Delusion):**
   - Ignores code elegance, test coverage, and architectural beauty.
   - Looks exclusively at stranger behavior (clicks, waitlist signups, purchases, replies, repeat usage) and asks: _Did anyone who doesn't already know Daniel actually care enough to take action or pay?_

### Anti-Sycophancy Rules (For Any Agent Running a Board Review)

- **Never open with hollow praise** for clean code, high coverage, or engineering velocity when external revenue is $0 or Axe > 50%.
- **Always cite exact numbers, repo names, issue numbers, and dates.** Vague encouragement is forbidden.
- **Must produce at least 3 uncomfortable truths and at least 1 explicit `FREEZE` or `KILL` recommendation** whenever Axe > 50% or Backlog > 40 open items.
- **Separate engineering wins from business progress:** Shipping a great tool is an engineering milestone; getting a stranger to use or pay for it is a business milestone.

---

## 4. Corporate Ceremonies & Calendar Cadence (`human@borch.ai`)

All recurring ceremonies are scheduled on `human@borch.ai` (`America/Denver`, solo blocks, zero external invites):

| Ceremony | Cadence | Schedule (MT) | Duration | Purpose & Output |
| :--- | :--- | :--- | :--- | :--- |
| **Weekly Friday Hygiene + External Pulse** | Weekly (Fridays, starts Jan 8, 2027) | 4:30 PM – 4:45 PM MT | 15 min | Merge weekly Dependabot PRs, check open PRs ≤ 2, confirm clean `main`, and log one external-world touchpoint. |
| **Board Meeting #1 & Q1 2027 Gate Review** | Inaugural milestone (after 3 months of Q1 data) | Sun, Mar 28, 2027 (10:00 AM – 11:00 AM MT) | 60 min | First formal Board review after 3 months of steady-state Q1 execution; verify Book #1 live + Wave 1–2 ad telemetry; set Q2 "Shots on Goal" bets. |
| **Monthly Board Meeting** | Monthly (1st Sunday, starts May 2, 2027) | 9:00 AM – 9:45 AM MT | 45 min | Update `docs/governance/ledger.md`, review automated Board Packet + Three Hard Truths, lock top 3 priorities for the month, and merge audit PR. |
| **Q2 2027 Gate Review** | One-off milestone | Sun, Jun 27, 2027 (10:00 AM – 11:00 AM MT) | 60 min | Compare external pull across stories, tools, and public presence; prepare Q3 tightening options. |
| **Q3 2027 Tightening Gate** | One-off milestone | Sun, Sep 26, 2027 (10:00 AM – 11:00 AM MT) | 60 min | Formal portfolio cut: kill/freeze zero-signal bets, concentrate on 1–2 winners to clear **Rung 1 ($300/mo)** and map Rungs 2–3. |

---

## 5. Automation Roadmap (Keep Governance Lean)

1. **v0.1 (Now — Dec 2026):** Charter (`COMPANY.md`), protocol (`board-protocol.md`), Markdown ledger (`ledger.md`), and quiet Q1 2027 data collection (no premature Board Meeting #0 grading over a holiday build sprint).
2. **v0.2 (`borch-ai/.github#86`):** Zero-dependency `scripts/board_packet.py` collecting 30-day/90-day Axe-vs-Wood stats, open PRs, Project #4 counts, Lighthouse stats, and ledger summary in time for **Board Meeting #1 (2027-03-28)**.
3. **v0.3 (`borch-ai/.github#87`):** Scheduled monthly GitHub Action (`.github/workflows/monthly-board-packet.yml`) running on the 1st of each month (starting May 2027) to open a Draft PR containing the raw monthly packet ahead of the 1st-Sunday Board Meeting.

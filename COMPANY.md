# Borch, LLC (`borch-ai`) — Company Charter

This document is the durable **company-level charter** for **Borch, LLC (`borch-ai`)**. Whereas [`PUNCHLIST.md`](./PUNCHLIST.md) governs engineering execution and repository tiers, `COMPANY.md` governs _why the company exists, how it measures value, how it allocates time and money, and how it stops itself from drifting into pure tool-building_.

---

## 1. Mission & Craft Thesis ("Working the Plane")

AI is permanent, and it is widening the economic and capability divide. Fighting technology is a losing strategy; hoping a one-click prompt replaces human judgment is an equally hollow illusion.

**Borch-AI exists to help people who are up for the adventure and willing to work hard cross that gap.**

Our craft thesis is **working the plane**:

- Like a sharp hand plane on rough timber, AI has real power and real rough edges.
- You only learn to smooth those edges by working inside the system—feeling the grain, building judgment, and shaping the output until human and machine fashion something more beautiful and capable than either could create alone.
- One determined operator (and eventually a tiny circle of deeply trusted builders) multiplied by AI can create world-scale impact—and leave behind stories, tools, and blueprints that help others stay on the right side of the divide.

---

## 2. Two-Track Operating Model

Borch-AI deliberately combines **creative ventures** and **tooling discovery**, keeping our public posture signal-driven rather than ego-driven:

1. **Stories & Imprints ("Modern Grimm's Fairy Tales"):** Use our publishing stack (`kiln` + `pithos` + `powerword`) to drive down the cost of producing genuinely great books—modern cautionary and courage tales that surface forgotten lessons and remind people to find strength in themselves again. Low production cost enables multiple high-craft shots on goal without betting the company on any single release.
2. **Tools & Systems (Earned Through Real Friction):** Every internal factory or workflow exists to solve bottlenecks discovered while shipping real products to real strangers. Tools graduate into standalone or external products only when real external demand—not engineering fascination—pulls them forward.
3. **Signal-Driven Public Posture:** Whether audiences pull more toward our imprints/stories, our tools, or founder-led front-of-house teaching is an empirical question. We follow external signal and stay willing to evolve as that signal shifts.

> **Working From the Edges Inward:** Both halves of our strategy reinforce each other. The center of the curve rarely wakes up looking for a new way to operate—the people ready to listen live at the edges, carrying real anxiety about where the world is heading or holding unorthodox views outside consensus. Market-discovery mechanics like `kiln/STRATEGY.md`'s **Anxiety Index** exist to find where people are already awake and searching; our stories and tools exist to meet them there and turn that unease into agency, craft, and strength—shifting the center of the curve from the edges inward.

---

## 3. The Three-Rung Financial Ladder

We hold both **financial discipline (the floor)** and **world-scale ambition (the ceiling)** explicitly so neither distorts the other:

| Rung | Target | Definition of Done | Target Horizon |
| :--- | :--- | :--- | :--- |
| **Rung 1 — Self-Funding Floor** | **$300/month net** | Covers hard out-of-pocket cash burn (LLM/API spend, cloud infra, domains, software subscriptions, LLC overhead). Company costs $0/month out of pocket. | **Tighten at Q3 2027 Gate; reach in Q4 2027** |
| **Rung 2 — Time Recoupment** | **Real hourly compensation** | Covers hard burn _plus_ honest market hourly pay for nights/weekends invested; validates real unit economics beyond hobby cash. | **2028** |
| **Rung 3 — Escape Velocity** | **100% salary replacement** | Replaces full-time day-job compensation so Borch-AI buys back 100% of founder time and compounds shareholder value. | **Long-Term North Star** |

**Leverage Principle:** Rung 1 ($300/mo) and Rung 3 (salary replacement) obey different physics. A catalog of books can clear Rung 1 and fund ongoing R&D, which is valuable oxygen—but reaching Rung 3 requires at least one compounding, high-leverage engine (scalable software/tools, durable IP catalog, or high-trust media/education). Every Quarterly Gate Review evaluates both near-term Rung 1 progress and long-term Rung 3 leverage.

---

## 4. 2027 Horizon Plan (Explore → Tighten)

Borch-AI gives itself **three quarters (Q1–Q3 2027)** to explore, ship real proof points, and collect external market signal before tightening capital and effort onto cost recoupment.

### Q1 2027 (Jan–Mar) — Smooth Execution & Quiet Calibration

- Ship Book #1 (_If You Give a Human a Phone at Midnight_) live on KDP with verified ASIN and initial BSR/sales telemetry (`borch-ai/kiln#73`).
- Execute Paid Validation Waves 1–2 (`borch-ai/kiln#74`, $150 total across Reddit Ads vs. Meta Ads) and capture clean Lighthouse attribution signal on real strangers.
- Establish quiet monthly cash/burn tracking in [`docs/governance/ledger.md`](./docs/governance/ledger.md) and collect three full months of steady-state operating data before formal Board scoring begins at **Inaugural Board Meeting #1 (2027-03-28)**.
- **Guardrail:** Keep execution smooth and sustainable; avoid speculative internal tooling or new repositories unless directly unblocking a live external launch or measurement.

### Q2 2027 (Apr–Jun) — Shots on Goal (Stories + Outward Signal)

- Produce and test Book #2 with lower unit cost, piloting the "Modern Grimm's" voice/positioning where appropriate (`borch-ai/kiln#83` or successor).
- Ship **1–2 small outward experiments** outside KDP (e.g., an extracted tool, public workflow artifact, or front-of-house writing/demo) specifically testing what pulls hard-working AI adapters in.
- Automate the monthly Board Packet signal collector (`borch-ai/.github#85`, `#86`, `#87`).

### Q3 2027 (Jul–Sep) — The Tightening Gate

- Convene the **Q3 2027 Tightening Gate Review (2027-09-26)** with 9 months of real burn, revenue, and external-signal history.
- Issue explicit `DOUBLE DOWN` / `HOLD` / `KILL` verdicts on every active venture and repository.
- Freeze or sunset zero-pull experiments and commit Q4 2027 focus exclusively to the 1–2 highest-signal paths to cross **Rung 1 ($300/mo sustainable)** while keeping a credible bridge toward Rungs 2 and 3.

---

## 5. Anti-Axe-Sharpening Guardrails

As a technologist operating a fleet of AI agents, the single highest risk to Borch-AI is **productive-looking internal engineering that never touches a paying stranger**. The following company guardrails override engineering excitement:

1. **Axe-vs-Wood Ratio Ceiling (`≤ 50%` Axe):** Across Tier 1 and Tier 2 company repositories (excluding Tier 3 personal repos such as `trains` and `inkling`), at least **50% of substantive monthly engineering activity** should move **Wood** (live public pages, published books, paid/organic distribution, customer-facing product features, direct launch blockers) rather than **Axe** (CI hardening, build-system migrations, internal refactors, governance scripts, frozen-tier rewrites). Two consecutive months above 50% Axe triggers a mandatory **Board Red Alert** and an immediate internal-tooling freeze.
2. **External Contact Cadence (`≤ 14` Days):** No more than 14 calendar days may pass without shipping or exposing something new to real strangers (a book launch, landing-page update, ad wave, public tool release, or direct reader/user outreach).
3. **WIP & Hygiene Discipline:** Maintain `PUNCHLIST.md`'s strict `WIP = 1` active task limit and `≤ 2` open non-Dependabot Tier 1/2 PRs org-wide.
4. **Strict Day-Job Firewall:** Borch, LLC (`borch-ai`) remains 100% isolated from employer accounts, time, devices, networks, and data—zero exceptions.

---

## 6. Governance & Corporate Ceremonies

Objective self-evaluation is hard for a solo founder. Borch-AI operates a lightweight **Supervisory Board Protocol** documented in [`docs/governance/board-protocol.md`](./docs/governance/board-protocol.md):

- **Weekly Friday Hygiene + External Contact Pulse (15 min):** Merge weekly Dependabot PRs, check `≤ 2` open PRs, and answer one question: _What touched the outside world this week?_
- **Inaugural Board Meeting #1 & Q1 2027 Gate Review (60 min, Sun, Mar 28, 2027):** First formal Board review after 3 full months of steady-state Q1 execution.
- **Monthly Board Meeting (45 min, 1st Sunday of every month starting May 2027):** Review the automated Board Packet (cash burn vs. revenue, Axe-vs-Wood ratio, days since external contact, experiment scorecard) and read **The Three Hard Truths** from the CFO, Skeptical Operator, and Market Voice lenses.
- **Q2 & Q3 2027 Gate Reviews (60 min, Sun, Jun 27 & Sun, Sep 26, 2027):** Formal portfolio reallocation and horizon-gate decisions.

See [`docs/README.md`](./docs/README.md) for the live index of governance specs, ledgers, and dated Board Meeting audits.

# .github

<p align="center">
  <img src="assets/logo.png" width="400" alt="Borch-AI Org Nexus Logo">
</p>

This repository acts as the **Central Nexus & Configuration Registry** for the `borch-ai` organization. It hosts shared workflows, issue and pull request templates, contribution guidelines, and global organizational settings.

---

## ⚙️ Repository Structure

```text
├── assets/
│   └── logo.png              # Org Nexus logo
├── COMPANY.md                # Borch, LLC company charter, financial rungs & 2027 gates
├── PUNCHLIST.md              # Engineering guardrails, repo tiers & issue entry points
├── docs/
│   ├── README.md             # Canonical org documentation index
│   ├── build-contract.md     # Org-wide build task contract (v1)
│   ├── governance/           # Board of Directors protocol & monthly cash/experiment ledger
│   └── audits/               # Dated Board Meeting packets & baseline audits
├── CONTRIBUTING.md           # Organization-wide contribution guidelines
├── CODEOWNERS                # Shared repository ownership assignments
└── .github/
    ├── actions/
    │   └── setup-build-runner/      # Composite action for Make/Task runner detection
    ├── workflows/            # Reusable GitHub Actions Workflows
    │   ├── ci-self-test.yml         # Self-test validation of workflows
    │   ├── go-ci-with-sibling.yml   # Go project testing with a sibling package
    │   ├── go-ci-standalone.yml     # Standalone Go project testing
    │   ├── pr-title.yml             # Conventional Commit title verification
    │   ├── pr-description.yml       # PR template validation check
    │   ├── markdown-lint.yml        # Markdown linting
    │   ├── release.yml              # Automated tagging & releases
    │   └── scorecard.yml            # OpenSSF Security Scorecard scans
    └── ISSUE_TEMPLATE/       # Shared bug report & feature templates
```

---

## 🏗️ Build System & Task Contract

The **[Build Task Contract v1](docs/build-contract.md)** defines the standard target interface across Borch-AI repositories. It standardizes quality gates (`all`, `build`, `test`, `lint`, `fmt`, `tidy`, `vuln`, `check-coverage`, `clean`, `install-hooks`) and shared variables (`MIN_COVERAGE`, `POWERWORD`, `VERSION`) for Go and Python repositories under the Phase 2 Taskfile rollout (beginning with the Kiln pilot). Note that Docker/Node-heavy repositories (such as Lamplighter, Knurl, and study-systems) are explicitly out of scope for v1.

- **Contract Specification:** [docs/build-contract.md](docs/build-contract.md)
- **Phase 2 Migration Roadmap:** [ROADMAP.md](ROADMAP.md) (Taskfile build paradigm)

---

## 🔒 Security & Reusable Workflows

To ensure maximum security and protect against supply chain attacks, downstream factories (`pithos`, `aeolian`, `lighthouse`, `daedalus`, `lamplighter`) consume these workflows using **strict commit SHA pinning**:

```yaml
jobs:
  run:
    uses: borch-ai/.github/.github/workflows/go-ci-with-sibling.yml@89b5ce47890d1cf60a71826f915ad5769f47e8f4 # v1.0.0
```

- **Automated Tagging:** When updates are merged into the `main` branch of this repository, an automated post-merge `release.yml` job triggers, calculates the next semantic version tag from conventional commits, and creates a Git release.
- **Auto-Advancing Pins:** Downstream repositories use Dependabot (configured with `github-actions` ecosystems) to automatically detect these new tags, resolve them to the new commit SHA, and open PRs to advance the pins.

### Retired Workflows

- **`link-task-issue.yml`** *(retired in `borch-ai/.github#70`)*: Previously checked out and built `powerword` on PR edits to auto-append `Closes #N` from Markdown plan files. Now that GitHub Issues + Org Project `#4` are the single source of truth, `pr-description.yml` enforces both the template headings and an explicit GitHub issue link (`Closes #XX`, `Relates to #XX`, or `No-Issue: <reason>` when `require_issue_link` is enabled, the default). Frozen repositories pinned to older commit SHAs remain unaffected until upgraded.

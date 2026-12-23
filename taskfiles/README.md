# Borch-AI Shared Taskfiles

This directory contains reusable, contract-conforming [Taskfile](https://taskfile.dev) definitions shared across the Borch-AI organization.

## Requirements

- **Task Version:** Task `v3.54.0` or higher.
  - Remote Taskfiles are generally available and enabled by default without feature flags starting in Task v3.53.0+.
  - Install Task via `go install github.com/go-task/task/v3/cmd/task@v3.54.0` or your package manager.

## Available Taskfiles

- **`taskfiles/go.yml`**: Shared Go build tasks conforming to [Build Task Contract v1](../docs/build-contract.md). Provides all 10 required contract tasks (`all`, `build`, `test`, `lint`, `fmt`, `tidy`, `vuln`, `check-coverage`, `clean`, `install-hooks`).
- **`taskfiles/hooks.yml`**: Shared Git hook management tasks. Provides `install-hooks` to install the standard pre-push hook into `.git/hooks/pre-push`.
- **`taskfiles/pr-review.yml`**: Shared 4-round `Lite` Copilot PR approval loop tasks (`pr-install`, `pr-wait`, `pr-threads`, `pr-resolve`, `pr-ack`, `pr-rerequest`, `pr-loop-reset`) backed by zero-dependency [`scripts/pr_review.py`](../scripts/pr_review.py).

## Distribution Mechanism: Remote Include

Repositories include the shared taskfile directly from `.github` tagged releases via HTTPS remote includes. Task validates checksums and caches the downloaded taskfile locally under `.task/`.

### First-Use Trust & Automation Setup

Task requires trust verification before executing remote Taskfiles:

- **Interactive Approval:** On initial execution in a developer terminal, Task prompts:

  ```text
  The task you are attempting to run depends on the remote Taskfile at "https://...".
  --- Make sure you trust the source of this Taskfile before continuing ---
  Continue? [y/N]
  ```

  Entering `y` approves and caches the remote Taskfile locally under `.task/`.
- **Noninteractive CI Runners & Automation:** Headless CI environments cannot answer interactive prompts. To automate execution:
  - **Checksum Pinning (Recommended):** Add `checksum: <sha256>` to the include declaration. When pinned, Task verifies the download checksum and bypasses the trust prompt.
  - **Automation Flag:** Alternatively, run Task with `--yes` (or `-y`), for example `task --yes all`, to automatically approve remote downloads.

### Consuming in a Go Repository

Create or update `Taskfile.yml` in the repository root:

```yaml
# https://taskfile.dev
version: '3'

vars:
  POWERWORD: '{{.POWERWORD | default "powerword"}}'
  MIN_COVERAGE: '{{.MIN_COVERAGE | default .COVERAGE_THRESHOLD | default "91"}}'

includes:
  org:
    taskfile: https://raw.githubusercontent.com/borch-ai/.github/v0.3.0/taskfiles/go.yml
    # Optional sha256 checksum pinning (recommended for headless CI runners):
    # checksum: <sha256-checksum>
    vars:
      POWERWORD: '{{.POWERWORD}}'
      MIN_COVERAGE: '{{.MIN_COVERAGE}}'

tasks:
  all:
    desc: Run standard quality gate
    cmds:
      - task: org:all

  build:
    desc: Build binary artifacts
    cmds:
      - task: org:build

  test:
    desc: Run unit tests with race detection and coverage
    cmds:
      - task: org:test

  lint:
    desc: Run static analysis
    cmds:
      - task: org:lint

  fmt:
    desc: Format source code
    cmds:
      - task: org:fmt

  tidy:
    desc: Tidy dependencies
    cmds:
      - task: org:tidy

  vuln:
    desc: Scan dependencies for vulnerabilities
    cmds:
      - task: org:vuln

  check-coverage:
    desc: Verify test coverage threshold
    cmds:
      - task: org:check-coverage

  clean:
    desc: Remove build artifacts
    cmds:
      - task: org:clean

  install-hooks:
    desc: Install pre-push git hook
    cmds:
      - task: org:install-hooks
```

## Overriding Tasks and Variables

### Variable Overrides

The shared taskfile exposes the following overridable variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `MIN_COVERAGE` | `91` (or `.COVERAGE_THRESHOLD`) | Minimum code coverage percentage required by `check-coverage`. |
| `POWERWORD` | `powerword` | Command or path used to invoke Powerword tooling. |
| `VERSION` | `dev` | Semantic version string injected into binaries via linker flags. |
| `LDFLAGS` | `-s -w -X main.version={{.VERSION}}` | Go linker flags passed during `go build`. |
| `BINARIES` | Directories under `cmd/` | Space- or newline-separated list of binary names to compile. |
| `BIN_DIR` | `bin` | Target directory for compiled binaries. |
| `TEST_PKGS` | `./...` | Package pattern evaluated by `go test`. |
| `COVERPKG` | `./...` | Package pattern evaluated for coverage calculations. |
| `COVERAGE_PROFILE` | `coverage.out` | Output file path for test coverage profile data. |

To override a variable for your repository, define it in the root `Taskfile.yml` and forward it in the `includes.org.vars` map:

```yaml
vars:
  MIN_COVERAGE: '85'
  BINARIES: 'server worker'

includes:
  org:
    taskfile: https://raw.githubusercontent.com/borch-ai/.github/v0.3.0/taskfiles/go.yml
    vars:
      MIN_COVERAGE: '{{.MIN_COVERAGE}}'
      BINARIES: '{{.BINARIES}}'
```

### Task Overrides & Root Qualification

Composite tasks in `taskfiles/go.yml` (such as `all` and `check-coverage`) invoke contract tasks using root-qualified references (e.g. `:build`, `:lint`, `:vuln`, `:check-coverage`, `:test`).

This ensures that if a consuming repository overrides a specific task in its root `Taskfile.yml`, executing `task all` or triggering pre-push validation honors the repository's root override:

```yaml
tasks:
  # Custom build task overriding the shared default
  build:
    desc: Custom build with CGO enabled
    cmds:
      - CGO_ENABLED=1 go build -o bin/custom ./cmd/custom
```

## Consuming the PR Review Loop (`taskfiles/pr-review.yml`)

Add `taskfiles/pr-review.yml` with `flatten: true` to expose all 7 PR review tasks (`pr-install`, `pr-wait`, `pr-threads`, `pr-resolve`, `pr-ack`, `pr-rerequest`, `pr-loop-reset`) at the root of any Go or Python repository:

```yaml
includes:
  review:
    taskfile: https://raw.githubusercontent.com/borch-ai/.github/<commit-sha-or-tag>/taskfiles/pr-review.yml
    checksum: '<sha256-of-taskfiles/pr-review.yml>'
    flatten: true
    vars:
      PR_REVIEW_REF: '<commit-sha-or-tag>'
      PR_REVIEW_SHA256: '<sha256-of-scripts/pr_review.py>'
```

Pinning both the remote Taskfile (`checksum:` + immutable commit SHA or release tag) and `PR_REVIEW_SHA256` ensures both the Taskfile shell commands and the downloaded Python script are verified fail-closed before execution.

Install the shared zero-dependency Python driver once per machine (or override `PR_REVIEW_SCRIPT` / keep a local `./scripts/pr_review.py`):

```bash
task pr-install
```

By default `pr-install` fails closed unless `PR_REVIEW_REF` is an immutable semver tag (`vX.Y.Z`) or 40-char commit SHA **and** `PR_REVIEW_SHA256` is a 64-char hex digest. Pass `PR_REVIEW_ALLOW_UNVERIFIED=true` only for explicit local/dev opt-in.

### PR Review Loop Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `PYTHON` | `python3` | Python 3.9+ interpreter used to invoke `pr_review.py` (stdlib only). |
| `PR_REVIEW_SCRIPT` | `""` | Explicit path to `pr_review.py` (takes precedence over `./scripts/pr_review.py` and `PR_REVIEW_CACHE_DIR`). |
| `PR_REVIEW_CACHE_DIR` | `~/.local/share/borch-ai` | Directory where `task pr-install` stores the shared `pr_review.py` copy. |
| `PR_REVIEW_REF` | `""` | Required immutable semver tag (`vX.Y.Z`) or 40-char commit SHA of `borch-ai/.github` fetched by `task pr-install`. |
| `PR_REVIEW_SHA256` | `""` | Required 64-char SHA-256 hex digest verified during `task pr-install` (and verified before every `pr-*` invocation when set). |
| `PR_REVIEW_ALLOW_UNVERIFIED` | `""` | Set to `true` to explicitly opt out of immutable-ref and SHA-256 enforcement during `task pr-install`. |
| `BORCH_PR_MAX_ROUNDS` | `4` | Default maximum Copilot review rounds enforced by `pr-wait` and `pr-rerequest`. |

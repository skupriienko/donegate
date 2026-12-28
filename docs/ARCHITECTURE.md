# Architecture: `donegate` (v0.1.2)

`donegate` stops autonomous coding agents from declaring victory without proof. It is a zero-dependency Python (`>=3.11`) **Proof-of-Done completion gate**, repository readiness scorer, AST doc-sync detector, `SKILL.md` `<4 KB` linter, PEP 639 manifest hygiene auditor, and AST architect KPI tracker exposed via CLI (`donegate`) and 5-tool Stdio MCP (`donegate-mcp`, `protocolVersion: 2026-07-28`).

## System Pipeline (ASCII Architecture)

```text
+-----------------------------------------------------------------------+
|  Entrypoints: CLI (`donegate`) | MCP (`donegate-mcp`) | Python API    |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  Plane 1: Completion Gate & Readiness Auditors (`engine.py`)          |
|    - `verify_completion_gate` : exit codes, tests_passed==total >= 1  |
|    - `audit_repo_readiness`   : README, LICENSE, NOTICE, pyproject    |
|    - `detect_doc_drift`       : AST public exports vs README.md       |
|    - `lint_skill_markdown`    : <4096 B, frontmatter, secret hygiene  |
|    - `audit_manifest_hygiene` : PEP 639 pyproject & rust/Cargo.toml   |
|    - `compute_architect_kpis` : file/func counts, max lines, branches |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  Plane 2: Models & License Guard (`models.py` | `license_guard.py`)   |
|  - `Severity`, `RuleFinding`, `ArchitectKpiSummary`, `ReadinessReport`|
|  - `CompletionGateResult`, `LicenseStatus`, `check_license_status`    |
+-----------------------------------------------------------------------+
                                   |
                                   v
+-----------------------------------------------------------------------+
|  Plane 3: Deterministic JSON / Exit Code / Stdio MCP (`serve_stdio`)  |
|  - Zero runtime dependencies (`dependencies = []`, stdlib only)       |
+-----------------------------------------------------------------------+
```

## Module Layout & Real Symbols

| Module Path | Responsibility | Key Symbols / Contracts |
| :--- | :--- | :--- |
| `src/donegate/engine.py` | Core verification engines | `audit_repo_readiness`, `verify_completion_gate`, `detect_doc_drift`, `lint_skill_markdown`, `audit_manifest_hygiene`, `compute_architect_kpis` |
| `src/donegate/models.py` | Typed result models | `Severity`, `RuleFinding`, `ArchitectKpiSummary`, `CompletionGateResult`, `ReadinessReport` |
| `src/donegate/license_guard.py` | License status reporter | `LicenseStatus`, `check_license_status` |
| `src/donegate/cli.py` | CLI entrypoint (`donegate`) | `main()` — 5 subcommands (`audit-repo`, `completion-gate`, `lint-skill`, `architect-kpi`, `license`) |
| `src/donegate/mcp_server.py` | Stdio MCP server (`donegate-mcp`) | `main`, `handle_raw_line`, `serve_stdio` (5 MCP tools) |
| `src/donegate/py.typed` | PEP 561 typing marker | Full `mypy --strict` coverage (`python_version = "3.11"`) |

## Core Correctness Invariants

1. **Observed-Evidence Proof-of-Done:** `verify_completion_gate` requires `tests_exit_code == 0`, `tests_passed == tests_total >= 1`, `ruff_exit_code == 0`, `mypy_exit_code == 0`, and a non-empty `git_commit_sha`.
2. **AST-to-README Sync:** `detect_doc_drift` parses top-level public functions and classes via Python `ast` and flags exports missing from `README.md`.
3. **Bounded `SKILL.md` Hygiene:** `lint_skill_markdown` enforces the `< 4096` byte ceiling, required YAML frontmatter (`name:`, `description:`), and secret-pattern hygiene.
4. **Manifest Hygiene:** `audit_manifest_hygiene` checks `pyproject.toml` PEP 639 compliance and `rust/Cargo.toml` presence/structure.
5. **Zero Runtime Dependencies:** `dependencies = []` in `pyproject.toml`; pure Python `>=3.11` stdlib.
6. **Zero-Egress Verification:** All audits run locally without transmitting code, claims, or secrets externally.

## End-to-End Execution Flow

1. **Receive Claim or Path:** Accept `claim.json`, repository root, `SKILL.md`, or `src/` directory via CLI or `donegate-mcp`.
2. **Execute Selected Auditor:** Dispatch to `verify_completion_gate`, `audit_repo_readiness`, `lint_skill_markdown`, or `compute_architect_kpis`.
3. **Collect Findings:** Build typed `RuleFinding` entries with `Severity` levels and concrete remediation context.
4. **Compute Verdict:** Produce `CompletionGateResult`, `ReadinessReport`, or `ArchitectKpiSummary`.
5. **Emit Output:** Serialize deterministic JSON or text and return `0` (pass) or non-zero (fail).

## Typing, Quality & Verification Gates

- **Type Checking:** `mypy --strict` (`python_version = "3.11"`, `warn_return_any = true`, `warn_unused_configs = true`).
- **Linting & Style:** `ruff` (`line-length = 100`, `target-version = "py311"`, rules `E, F, I, UP, B, SIM`).
- **Testing Matrix:** `pytest -q` over `tests/`.
- **Compatibility:** Python 3.11 and 3.12. Apache-2.0 licensed.

## Performance & Resource Profile

| Command / Tool | Complexity | Memory Profile | Network Egress |
| :--- | :---: | :---: | :---: |
| `completion-gate` | `O(1)` claim fields | Constant | None (0 bytes) |
| `lint-skill` | `O(n)` `<4 KB` file | Constant | None (0 bytes) |
| `audit-repo` | `O(n)` repo files | Linear | None (0 bytes) |
| `architect-kpi` | `O(n)` AST bytes | Bounded per file | None (0 bytes) |
| `donegate-mcp` | Stateless JSON-RPC | Bounded | None (0 bytes) |

## AIAG-VDA FMEA (Failure Modes & Effects Analysis)

| # | Failure Mode | Effect | S | O | D | RPN | Mitigation |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | Agent fabricates `tests_passed == 0` pass claim | False victory declared | 9 | 3 | 2 | 54 | Enforce `tests_passed == tests_total >= 1` |
| 2 | Missing `git_commit_sha` in claim | Unauditable handoff | 8 | 3 | 2 | 48 | Require non-empty `git_commit_sha` |
| 3 | Secret leaked in `SKILL.md` | Credential exposure | 10 | 2 | 2 | 40 | Secret-pattern hygiene check in `lint_skill_markdown` |
| 4 | Bloated `SKILL.md` (`>= 4096` bytes) | Context truncation | 6 | 3 | 2 | 36 | Hard `< 4096` byte ceiling check |
| 5 | `README.md` omits new public API | Doc drift for users/agents | 5 | 4 | 3 | 60 | `detect_doc_drift` AST scan |
| 6 | Malformed `claim.json` | Unhandled crash | 5 | 3 | 2 | 30 | Strict schema check with clean error |
| 7 | Non-UTF-8 source file in `architect-kpi` | Decode exception | 4 | 3 | 2 | 24 | Clean UTF-8 guard |

## Security & Operational Boundaries

- **Does Not Execute Untrusted Tests:** Verifies *observed* exit codes and repository artifacts rather than running arbitrary test commands.
- **No Network Calls:** Safe for air-gapped CI/CD runners and confidential agent workspaces.
- **Non-Goals:** `donegate` does not replace running `pytest`, `ruff`, or `mypy`, and does not perform non-Python AST KPIs outside `pyproject.toml` / `rust/Cargo.toml`.

## Interactive Showcase & Packaging
- Live browser lab showcase: `https://skupriienko.github.io/#ai-lab`
- Console scripts: `donegate` and `donegate-mcp`.
- Build backend: `setuptools>=75.0.0`, Apache-2.0 licensed (`LICENSE`).

## 5-Subcommand & 5-Tool Surface
- `audit-repo` — full repository readiness score and `ReadinessReport`.
- `completion-gate` — deterministic Proof-of-Done check on `claim.json`.
- `lint-skill` — `SKILL.md` `<4 KB`, frontmatter, and secret-hygiene check.
- `architect-kpi` — AST complexity, max function lines, and import coupling KPIs.
- `license` — Apache-2.0 status (`check_license_status`).

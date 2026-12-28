# donegate

[![CI](https://github.com/skupriienko/donegate/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/donegate/actions/workflows/ci.yml)
![Version 0.1.1](https://img.shields.io/badge/version-0.1.1-blue.svg)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

**Stop coding agents from declaring victory without proof.** `donegate` is a zero-dependency Proof-of-Done completion gate, repository readiness scorer, AST doc-sync detector, `SKILL.md` linter, manifest hygiene auditor, and AST architect KPI tracker.

## The Problem: Agents Declaring Victory Without Proof

Autonomous coding agents routinely claim a task is complete without running tests, let `README.md` drift from actual Python exports, or ship bloated `SKILL.md` manifests with leaked credentials. `donegate` replaces self-reported "done" claims with deterministic, SHA-256-receipted quality gates before any release or handoff.

## Installation

```bash
pip install "git+https://github.com/skupriienko/donegate.git"
```

## Quickstart

See below for `donegate` details and runnable verification examples.


### CLI

```bash
# Score repository agent-readiness
donegate audit-repo . --format json

# Verify Proof-of-Done completion claim against observed tool exit codes
donegate completion-gate claim.json

# Lint a SKILL.md manifest (<4 KB ceiling, frontmatter, secret hygiene)
donegate lint-skill SKILL.md

# Compute AST complexity and coupling KPIs
donegate architect-kpi src/

# Inspect Apache-2.0 license status
donegate license
```

### Python API

```python
from pathlib import Path
from donegate import (
    audit_repo_readiness,
    compute_architect_kpis,
    verify_completion_gate,
)

readiness = audit_repo_readiness(Path("."))
gate = verify_completion_gate(
    {
        "tests_passed": 15,
        "tests_total": 15,
        "tests_exit_code": 0,
        "ruff_exit_code": 0,
        "mypy_exit_code": 0,
        "git_commit_sha": "abcdef1",
    }
)
kpis = compute_architect_kpis(Path("src"))
```

See [`examples/quickstart.py`](examples/quickstart.py) for a runnable end-to-end script.

## MCP Server Configuration

Add `donegate-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "donegate": {
      "command": "donegate-mcp",
      "args": []
    }
  }
}
```

## Competitive Comparison Matrix

| Capability | `donegate` | `pre-commit` | `commitizen` / `semantic-release` | `skill-validator` |
| :--- | :---: | :---: | :---: | :---: |
| Proof-of-Done `claim.json` gate | Built-in | No | No | No |
| `SKILL.md` `<4 KB` + secret lint | Built-in | Via hooks | No | Yes |
| AST-to-README doc-drift detector | Built-in | No | No | No |
| Runtime dependencies | `0` (stdlib) | Python/envs | Python/Node | Python/Actions |

See [Architecture](docs/ARCHITECTURE.md) and [Competitive Research](docs/COMPETITIVE_RESEARCH.md).

## Technical Architecture & Specialist Reference

- **`engine.py`**:
  - `audit_repo_readiness` — Evaluates `README.md`, `LICENSE`, `NOTICE`, `pyproject.toml`, `tests/test_*.py`, `SKILL.md`, manifest hygiene, KPIs, and doc sync into a `ReadinessReport`.
  - `verify_completion_gate` — Enforces Proof-of-Done (`tests_exit_code == 0`, `tests_passed == tests_total >= 1`, `ruff_exit_code == 0`, `mypy_exit_code == 0`, `git_commit_sha`) returning `CompletionGateResult`.
  - `detect_doc_drift` — Parses top-level public functions/classes via `ast` and flags symbols absent from `README.md`.
  - `lint_skill_markdown` — Enforces `< 4096` byte ceiling, YAML frontmatter (`name:`, `description:`), and secret-pattern hygiene.
  - `audit_manifest_hygiene` — Checks `pyproject.toml` PEP 639 compliance and `rust/Cargo.toml`.
  - `compute_architect_kpis` — Computes `ArchitectKpiSummary` (file count, function count, max function lines, max branch complexity, unique imports).
- **`models.py`**: `Severity`, `RuleFinding`, `ArchitectKpiSummary`, `CompletionGateResult`, `ReadinessReport`.
- **`license_guard.py`**: `LicenseStatus`, `check_license_status`.
- **`cli.py` & `mcp_server.py`**: `main`, `handle_raw_line`, `serve_stdio` exposing 5 CLI subcommands and 5 MCP tools.

See [`docs/spec.md`](docs/spec.md) for full rule and schema details.

## When NOT to Use

- Do not use `donegate` as a replacement for running `pytest`, `ruff`, or `mypy` themselves; it verifies observed exit codes and repository artifacts rather than executing your test suite.
- Do not use `donegate` for non-Python AST KPIs or multi-language monorepo dependency graphs outside `pyproject.toml` / `rust/Cargo.toml`.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Released under the **Apache-2.0** License. See [`LICENSE`](LICENSE) for full terms.

# agent-ready-completion-gate

[![CI](https://github.com/skupriienko/agent-ready-completion-gate/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/agent-ready-completion-gate/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Zero-dependency Agent Readiness Scorer, Proof-of-Done Completion Gate, AST-to-README Doc-Sync Detector, Skill Marketplace Linter, Manifest Hygiene Auditor, and AST Architect KPI Tracker.

## Why It Exists

Autonomous coding agents frequently declare victory without running tests, let `README.md` drift from actual Python exports, or ship bloated `SKILL.md` manifests with leaked credentials. `agent-ready-completion-gate` enforces objective, deterministic quality gates before any release or handoff.

## First-Principles Architecture

- **`engine.py`**:
  - `audit_repo_readiness` — Scores repository structure (`tests/`, `pyproject.toml`, `README.md`, `SKILL.md`, `AGENTS.md`).
  - `verify_completion_gate` — Proof-of-Done gate rejecting unverified pass claims without observed test, lint, and typecheck exit codes.
  - `detect_doc_drift` — AST-to-README symbol comparator flagging undocumented public functions/classes or stale references.
  - `lint_skill_markdown` — Validates `SKILL.md` YAML frontmatter (`name`, `description`), `<4 KB` size ceiling, and secret/path hygiene.
  - `audit_manifest_hygiene` — Audits `pyproject.toml` (PEP 639 license/classifier hygiene, pinned deps) and `Cargo.toml`.
  - `compute_architect_kpis` — Tracks AST function length, nesting depth, and cyclomatic complexity budgets.
- **`cli.py` & `mcp_server.py`**: 5 CLI subcommands (`audit-repo`, `completion-gate`, `lint-skill`, `architect-kpi`, `license`) and 5 MCP tools.

## Installation

```bash
pip install "git+https://github.com/skupriienko/agent-ready-completion-gate.git"
```

## CLI Quickstart

```bash
agent-ready-completion-gate audit-repo . --json
agent-ready-completion-gate completion-gate --pytest-exit 0 --ruff-exit 0
agent-ready-completion-gate lint-skill SKILL.md
agent-ready-completion-gate architect-kpi src/
```

## Python API Quickstart

```python
from agent_ready_completion_gate import (
    audit_repo_readiness,
    compute_architect_kpis,
    verify_completion_gate,
)

readiness = audit_repo_readiness(".")
gate = verify_completion_gate({"pytest": 0, "ruff": 0})
kpis = compute_architect_kpis("src/")
```

## MCP Server Configuration

Add `agent-ready-completion-gate-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "agent-ready-completion-gate": {
      "command": "agent-ready-completion-gate-mcp",
      "args": []
    }
  }
}
```

## License

Released under the **Apache-2.0** License. See [`LICENSE`](LICENSE) for full terms.

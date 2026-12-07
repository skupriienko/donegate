# agent-ready-completion-gate

Consolidated 7-in-1 Open-Source (Apache-2.0) **Agent Readiness & Proof-of-Done** toolkit:

1. **agent-ready & Agent Readiness Auditor**: Scores repository readiness (`tests/`, `pyproject.toml`, `README.md`, `SKILL.md`, `AGENTS.md`).
2. **completion-gate**: Proof-of-Done verifier blocking fake pass claims without observed test/lint/typecheck exit codes.
3. **Auto Doc Sync**: AST-to-README drift detector comparing public Python symbols against `README.md`.
4. **Skill Marketplace Linter**: Validates `SKILL.md` YAML frontmatter (`name`, `description`), `<4KB` ceiling, and secret/path hygiene.
5. **Cargo-manifesto**: Checks `pyproject.toml` (PEP 639 license/classifier hygiene, zero unpinned deps) and `Cargo.toml`.
6. **Architect_kpi.py**: Tracks AST function length, branch complexity, and module import fan-out.
7. **Canonical SHA-256 Receipt**: Deterministic audit digest.

## Quick Start

```bash
PYTHONPATH=src python3 -m agent_ready_completion_gate.cli audit-repo .
PYTHONPATH=src python3 -m agent_ready_completion_gate.mcp_server
PYTHONPATH=src pytest -W error
```

## License

Apache License 2.0 (`LICENSE`).

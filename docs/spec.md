# donegate Specification (`v0.1.1`)

## Overview

`donegate` is a zero-dependency Python library, CLI, and MCP (`2026-07-28`) stdio server that enforces deterministic release and handoff gates for autonomous coding agents.

## Rule Engine (`RULE_ENGINE_VERSION = "1.0.0"`)

| Rule ID | Function | Purpose |
| :--- | :--- | :--- |
| `AGENT-READY-01` | `audit_repo_readiness(repo_dir)` | Checks required files (`README.md`, `LICENSE`, `NOTICE`, `pyproject.toml`), `tests/test_*.py`, `SKILL.md`, manifest hygiene, KPIs, and doc sync. |
| `POD-GATE-02` | `verify_completion_gate(claim)` | Rejects completion claims unless `tests_exit_code == 0`, `tests_total >= 1`, `tests_passed == tests_total`, `ruff_exit_code == 0`, `mypy_exit_code == 0`, and `len(git_commit_sha.strip()) >= 7`. |
| `DOC-SYNC-03` | `detect_doc_drift(src_dir, readme_path)` | Parses top-level public functions/classes in `src_dir` via `ast` and flags symbols absent from `README.md`. |
| `SKILL-LINT-04` | `lint_skill_markdown(skill_path)` | Enforces `< 4096` bytes ceiling, YAML frontmatter (`name:` and `description:`), and zero hardcoded secret patterns. |
| `MANIFEST-05` | `audit_manifest_hygiene(repo_dir)` | Validates `pyproject.toml` PEP 639 (`license` string vs `License ::` classifier conflict) and `rust/Cargo.toml`. |
| `ARCH-KPI-06` | `compute_architect_kpis(src_dir)` | Computes Python file count, function count, max function lines, max branch complexity, and unique imports. |
| `AUDIT-SHA-07` | `_sha256_canonical(payload)` | Generates deterministic SHA-256 receipts over canonical sorted JSON. |

## CLI Subcommands

- `donegate audit-repo <repo_dir> [--format json|text]`
- `donegate completion-gate <claim_json>`
- `donegate lint-skill <skill_file>`
- `donegate architect-kpi <src_dir>`
- `donegate license`

## MCP Tools (`donegate-mcp`)

- `audit_repo_readiness(repo_path)`
- `verify_completion_gate(tests_passed, tests_total, tests_exit_code, ruff_exit_code, mypy_exit_code, git_commit_sha)`
- `lint_skill_manifest(skill_path)`
- `compute_architect_kpis(src_path)`
- `check_license_status()`

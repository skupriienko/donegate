---
name: agent-ready-completion-gate
description: OSS Apache-2.0 Agent Readiness Scorer, Proof-of-Done Completion Gate, Auto Doc Sync, Skill Marketplace Linter, Manifest Hygiene, and AST Architect KPI Tracker.
---

# agent-ready-completion-gate

Score repository agent-readiness, enforce Proof-of-Done completion gates, detect AST-to-README doc drift, lint `SKILL.md` manifests, audit `pyproject.toml`/`Cargo.toml` hygiene, and compute AST coupling/complexity KPIs with zero runtime dependencies.

## CLI Usage

```bash
# Score repository agent readiness
agent-ready-completion-gate audit-repo . --format json

# Verify Proof-of-Done completion claim against observed tool outputs
agent-ready-completion-gate completion-gate claim.json

# Lint a SKILL.md file (<4KB, frontmatter, zero leaked paths/secrets)
agent-ready-completion-gate lint-skill SKILL.md

# Compute AST Architect KPIs (complexity, function length, fan-out)
agent-ready-completion-gate architect-kpi src/

# Start MCP stdio JSON-RPC 2.0 server (protocol 2026-07-28)
agent-ready-completion-gate-mcp
```

## Consolidated Capabilities

1. `AGENT-READY-01`: Repo agent-readiness scorer & auditor (`tests/`, `README.md`, `pyproject.toml`, `SKILL.md`).
2. `POD-GATE-02`: Proof-of-Done verifier blocking unverified or fake pass claims.
3. `DOC-SYNC-03`: AST-to-README drift detector for public symbols.
4. `SKILL-LINT-04`: Skill Marketplace Linter (`name`/`description` frontmatter, `<4KB`, no secrets).
5. `MANIFEST-05`: PEP 639 & `Cargo.toml` / `pyproject.toml` dependency hygiene.
6. `ARCH-KPI-06`: AST cyclomatic-like complexity, function length, and import fan-out KPIs.
7. `AUDIT-SHA-07`: Canonical SHA-256 audit receipt generation.

## MCP Tools (`2026-07-28`)

- `audit_repo_readiness`: Score repository agent-readiness, doc sync, manifest hygiene, and KPIs.
- `verify_completion_gate`: Enforce Proof-of-Done against observed test/lint/typecheck evidence.
- `lint_skill_manifest`: Validate `SKILL.md` frontmatter, size ceiling, and hygiene.
- `compute_architect_kpis`: Compute AST complexity and coupling KPIs for a Python directory.
- `check_license_status`: Inspect OSS Apache-2.0 license status.

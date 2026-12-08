"""Deterministic engine for Agent Readiness, Proof-of-Done, Doc Sync, Skill Lint & KPIs."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import tomllib
from pathlib import Path
from typing import Any

from .models import (
    ArchitectKpiSummary,
    CompletionGateResult,
    ReadinessReport,
    RuleFinding,
    Severity,
)

RULE_ENGINE_VERSION = "1.0.0"

RULES_EVALUATED: tuple[str, ...] = (
    "AGENT-READY-01",
    "POD-GATE-02",
    "DOC-SYNC-03",
    "SKILL-LINT-04",
    "MANIFEST-05",
    "ARCH-KPI-06",
    "AUDIT-SHA-07",
)

SKILL_MAX_BYTES = 4096
SECRET_PATTERN = re.compile(r"(?:sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})")
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def _sha256_canonical(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def compute_architect_kpis(src_dir: Path) -> ArchitectKpiSummary:
    """Compute AST coupling and complexity KPIs across Python files in src_dir."""
    if not src_dir.is_dir():
        return ArchitectKpiSummary(0, 0, 0, 0, 0)

    py_files = sorted(src_dir.rglob("*.py"))
    total_funcs = 0
    max_lines = 0
    max_branches = 0
    imports: set[str] = set()

    for py_path in py_files:
        try:
            tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".")[0])
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                total_funcs += 1
                end_ln = getattr(node, "end_lineno", node.lineno) or node.lineno
                fn_lines = max(1, end_ln - node.lineno + 1)
                if fn_lines > max_lines:
                    max_lines = fn_lines
                branches = 1
                for sub in ast.walk(node):
                    if isinstance(
                        sub, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.With)
                    ):
                        branches += 1
                if branches > max_branches:
                    max_branches = branches

    return ArchitectKpiSummary(
        python_files=len(py_files),
        total_functions=total_funcs,
        max_function_lines=max_lines,
        max_branch_complexity=max_branches,
        unique_imports=len(imports),
    )


def detect_doc_drift(src_dir: Path, readme_path: Path) -> tuple[str, ...]:
    """Detect public top-level Python functions/classes missing from README.md."""
    if not src_dir.is_dir() or not readme_path.is_file():
        return ()
    readme_text = readme_path.read_text(encoding="utf-8")
    undocumented: list[str] = []
    for py_path in sorted(src_dir.rglob("*.py")):
        if py_path.name.startswith("_"):
            continue
        try:
            tree = ast.parse(py_path.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for node in tree.body:
            if (
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and not node.name.startswith("_")
                and node.name not in readme_text
            ):
                undocumented.append(node.name)
    return tuple(sorted(set(undocumented)))


def lint_skill_markdown(skill_path: Path) -> tuple[RuleFinding, ...]:
    """Lint SKILL.md for YAML frontmatter, <4KB ceiling, and secret hygiene."""
    findings: list[RuleFinding] = []
    if not skill_path.is_file():
        return (
            RuleFinding("SKILL-LINT-04", Severity.ERROR, "Missing SKILL.md file", str(skill_path)),
        )
    raw_bytes = skill_path.read_bytes()
    if len(raw_bytes) >= SKILL_MAX_BYTES:
        findings.append(
            RuleFinding(
                "SKILL-LINT-04",
                Severity.ERROR,
                f"SKILL.md size {len(raw_bytes)} bytes >= {SKILL_MAX_BYTES} byte limit",
                "SKILL.md",
            )
        )
    text = raw_bytes.decode("utf-8", errors="replace")
    m = FRONTMATTER_RE.match(text)
    if not m:
        findings.append(
            RuleFinding(
                "SKILL-LINT-04",
                Severity.ERROR,
                "SKILL.md missing YAML frontmatter block (--- ... ---)",
                "SKILL.md",
            )
        )
    else:
        fm = m.group(1)
        if "name:" not in fm or "description:" not in fm:
            findings.append(
                RuleFinding(
                    "SKILL-LINT-04",
                    Severity.ERROR,
                    "SKILL.md frontmatter must declare 'name:' and 'description:'",
                    "SKILL.md",
                )
            )
    if SECRET_PATTERN.search(text):
        findings.append(
            RuleFinding(
                "SKILL-LINT-04",
                Severity.ERROR,
                "Potential hardcoded secret token detected in SKILL.md",
                "SKILL.md",
            )
        )
    return tuple(findings)


def audit_manifest_hygiene(repo_dir: Path) -> tuple[RuleFinding, ...]:
    """Audit pyproject.toml and Cargo.toml for PEP 639 and dependency hygiene."""
    findings: list[RuleFinding] = []
    pyproj = repo_dir / "pyproject.toml"
    if not pyproj.is_file():
        findings.append(
            RuleFinding("MANIFEST-05", Severity.ERROR, "Missing pyproject.toml", "pyproject.toml")
        )
        return tuple(findings)

    try:
        data = tomllib.loads(pyproj.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        findings.append(
            RuleFinding("MANIFEST-05", Severity.ERROR, f"Invalid pyproject.toml: {exc}")
        )
        return tuple(findings)

    project = data.get("project")
    if not isinstance(project, dict):
        findings.append(
            RuleFinding("MANIFEST-05", Severity.ERROR, "Missing [project] table in pyproject.toml")
        )
        return tuple(findings)

    lic = project.get("license")
    classifiers = project.get("classifiers", [])
    if (
        isinstance(lic, str)
        and isinstance(classifiers, list)
        and any(isinstance(c, str) and c.startswith("License ::") for c in classifiers)
    ):
        findings.append(
            RuleFinding(
                "MANIFEST-05",
                Severity.ERROR,
                "PEP 639 conflict: omit 'License ::' classifier when license string is set",
                "pyproject.toml",
            )
        )

    deps = project.get("dependencies", [])
    if isinstance(deps, list) and deps:
        findings.append(
            RuleFinding(
                "MANIFEST-05",
                Severity.INFO,
                f"pyproject.toml declares {len(deps)} runtime dependencies",
                "pyproject.toml",
            )
        )

    cargo = repo_dir / "rust" / "Cargo.toml"
    if cargo.is_file():
        cargo_txt = cargo.read_text(encoding="utf-8")
        if "unsafe" in cargo_txt:
            findings.append(
                RuleFinding("MANIFEST-05", Severity.WARNING, "Cargo.toml references unsafe", "rust")
            )
    return tuple(findings)


def verify_completion_gate(claim: dict[str, Any]) -> CompletionGateResult:
    """Verify Proof-of-Done completion claim against observed test, lint, and typecheck gates."""
    blocked: list[str] = []

    tests_passed = claim.get("tests_passed")
    tests_total = claim.get("tests_total")
    tests_exit = claim.get("tests_exit_code")
    ruff_exit = claim.get("ruff_exit_code")
    mypy_exit = claim.get("mypy_exit_code")
    git_sha = claim.get("git_commit_sha")

    if not isinstance(tests_exit, int) or tests_exit != 0:
        blocked.append("tests_exit_code must be 0 (observed pytest run required)")
    if not isinstance(tests_total, int) or tests_total < 1:
        blocked.append("tests_total must be >= 1")
    if not isinstance(tests_passed, int) or tests_passed != tests_total:
        blocked.append("tests_passed must equal tests_total (no skipped/failed tests)")
    if not isinstance(ruff_exit, int) or ruff_exit != 0:
        blocked.append("ruff_exit_code must be 0")
    if not isinstance(mypy_exit, int) or mypy_exit != 0:
        blocked.append("mypy_exit_code must be 0")
    if not isinstance(git_sha, str) or len(git_sha.strip()) < 7:
        blocked.append("git_commit_sha must be a valid >=7-char commit SHA")

    passed = len(blocked) == 0
    receipt = _sha256_canonical(
        {
            "engine_version": RULE_ENGINE_VERSION,
            "passed": passed,
            "blocked_reasons": blocked,
            "tests_passed": tests_passed,
            "tests_total": tests_total,
            "git_commit_sha": git_sha,
        }
    )
    return CompletionGateResult(
        passed=passed,
        blocked_reasons=tuple(blocked),
        receipt_sha256=receipt,
    )


def audit_repo_readiness(repo_dir: Path) -> ReadinessReport:
    """Audit repository for agent readiness, doc sync, skill lint, manifest, and KPIs."""
    findings: list[RuleFinding] = []
    score = 100

    for req_file in ("README.md", "LICENSE", "NOTICE", "pyproject.toml"):
        if not (repo_dir / req_file).is_file():
            findings.append(
                RuleFinding(
                    "AGENT-READY-01",
                    Severity.ERROR,
                    f"Missing required repository file '{req_file}'",
                    req_file,
                )
            )
            score -= 15

    tests_dir = repo_dir / "tests"
    if not tests_dir.is_dir() or not any(tests_dir.rglob("test_*.py")):
        findings.append(
            RuleFinding(
                "AGENT-READY-01",
                Severity.ERROR,
                "Missing tests/ directory with test_*.py files",
                "tests/",
            )
        )
        score -= 20

    findings.extend(lint_skill_markdown(repo_dir / "SKILL.md"))
    findings.extend(audit_manifest_hygiene(repo_dir))

    src_dir = repo_dir / "src"
    kpis = compute_architect_kpis(src_dir)
    if kpis.max_function_lines > 200:
        findings.append(
            RuleFinding(
                "ARCH-KPI-06",
                Severity.WARNING,
                f"Max function length {kpis.max_function_lines} lines exceeds 200-line threshold",
                "src/",
            )
        )
        score -= 5

    undoc = detect_doc_drift(src_dir, repo_dir / "README.md")
    if undoc:
        findings.append(
            RuleFinding(
                "DOC-SYNC-03",
                Severity.INFO,
                f"{len(undoc)} public symbols not explicitly referenced in README.md",
                "README.md",
            )
        )

    err_count = sum(1 for f in findings if f.severity == Severity.ERROR)
    score = max(0, score - (err_count * 10))
    ordered_findings = tuple(findings)
    receipt = _sha256_canonical(
        {
            "engine_version": RULE_ENGINE_VERSION,
            "score": score,
            "kpis": kpis.to_dict(),
            "findings": [f.to_dict() for f in ordered_findings],
        }
    )
    return ReadinessReport(
        ready=err_count == 0,
        score=score,
        kpis=kpis,
        undocumented_symbols=undoc,
        findings=ordered_findings,
        receipt_sha256=receipt,
        rules_evaluated=RULES_EVALUATED,
    )

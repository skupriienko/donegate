"""Unit tests for agent-ready-completion-gate."""

from __future__ import annotations

from pathlib import Path

from agent_ready_completion_gate.engine import (
    audit_manifest_hygiene,
    audit_repo_readiness,
    compute_architect_kpis,
    detect_doc_drift,
    lint_skill_markdown,
    verify_completion_gate,
)


def _create_sample_repo(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text("# Demo\n\nUses `alpha_fn`.\n", encoding="utf-8")
    (root / "LICENSE").write_text("Apache-2.0\n", encoding="utf-8")
    (root / "NOTICE").write_text("Notice\n", encoding="utf-8")
    (root / "SKILL.md").write_text(
        "---\nname: demo\ndescription: demo skill\n---\n\n# demo\n",
        encoding="utf-8",
    )
    (root / "pyproject.toml").write_text(
        '[project]\nname = "demo"\nversion = "0.1.0"\nlicense = "Apache-2.0"\n'
        'dependencies = []\nclassifiers = ["Programming Language :: Python :: 3"]\n',
        encoding="utf-8",
    )
    (root / "src" / "demo").mkdir(parents=True)
    (root / "src" / "demo" / "core.py").write_text(
        "import json\n\ndef alpha_fn(x: int) -> int:\n"
        "    if x > 0:\n        return x\n    return 0\n",
        encoding="utf-8",
    )
    (root / "tests").mkdir()
    (root / "tests" / "test_core.py").write_text("def test_ok() -> None:\n    assert True\n")
    return root


def test_audit_repo_readiness_passes(tmp_path: Path) -> None:
    repo = _create_sample_repo(tmp_path / "repo")
    report = audit_repo_readiness(repo)
    assert report.ready is True
    assert report.score == 100
    assert report.kpis.python_files == 1
    assert report.kpis.total_functions == 1
    assert len(report.receipt_sha256) == 64


def test_completion_gate_pass_and_block() -> None:
    ok = verify_completion_gate(
        {
            "tests_passed": 16,
            "tests_total": 16,
            "tests_exit_code": 0,
            "ruff_exit_code": 0,
            "mypy_exit_code": 0,
            "git_commit_sha": "abc1234",
        }
    )
    assert ok.passed is True
    assert ok.blocked_reasons == ()

    blocked = verify_completion_gate(
        {
            "tests_passed": 15,
            "tests_total": 16,
            "tests_exit_code": 0,
            "ruff_exit_code": 1,
            "mypy_exit_code": 0,
            "git_commit_sha": "bad",
        }
    )
    assert blocked.passed is False
    assert len(blocked.blocked_reasons) == 3


def test_doc_drift_skill_lint_manifest_and_kpis(tmp_path: Path) -> None:
    repo = _create_sample_repo(tmp_path / "repo2")
    assert detect_doc_drift(repo / "src", repo / "README.md") == ()
    assert lint_skill_markdown(repo / "SKILL.md") == ()
    assert audit_manifest_hygiene(repo) == ()
    kpis = compute_architect_kpis(repo / "src")
    assert kpis.max_branch_complexity == 2
    assert kpis.unique_imports == 1


def test_lint_skill_detects_hardcoded_secret(tmp_path: Path) -> None:
    skill = tmp_path / "SKILL.md"
    gh_sample = "ghp_" + "123456789012345678901234"
    skill.write_text(
        f"---\nname: bad\ndescription: secret\n---\n\ngh_token={gh_sample}\n",
        encoding="utf-8",
    )
    findings = lint_skill_markdown(skill)
    assert any("secret" in f.message.lower() for f in findings)

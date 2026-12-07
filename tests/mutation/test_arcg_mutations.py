"""Mutation tests verifying each rule catches targeted faults."""

from __future__ import annotations

from pathlib import Path

from agent_ready_completion_gate.engine import (
    audit_manifest_hygiene,
    detect_doc_drift,
    lint_skill_markdown,
)
from tests.unit.test_arcg_rules import _create_sample_repo


def test_mutation_pep639_license_classifier_flagged(tmp_path: Path) -> None:
    repo = _create_sample_repo(tmp_path / "pep639")
    (repo / "pyproject.toml").write_text(
        '[project]\nname = "demo"\nversion = "0.1.0"\nlicense = "Apache-2.0"\n'
        'classifiers = ["License :: OSI Approved :: Apache Software License"]\n',
        encoding="utf-8",
    )
    findings = audit_manifest_hygiene(repo)
    assert any(f.rule_id == "MANIFEST-05" for f in findings)


def test_mutation_skill_oversized_or_missing_frontmatter_flagged(tmp_path: Path) -> None:
    skill = tmp_path / "SKILL.md"
    skill.write_text("# No frontmatter\n" + ("x" * 4200), encoding="utf-8")
    findings = lint_skill_markdown(skill)
    assert len(findings) >= 2


def test_mutation_undocumented_symbol_detected(tmp_path: Path) -> None:
    repo = _create_sample_repo(tmp_path / "drift")
    (repo / "src" / "demo" / "core.py").write_text(
        "def alpha_fn() -> None:\n    pass\n\ndef undocumented_beta() -> None:\n    pass\n",
        encoding="utf-8",
    )
    drift = detect_doc_drift(repo / "src", repo / "README.md")
    assert "undocumented_beta" in drift

"""Property-based invariant tests for readiness scoring, KPIs, and receipts."""

from __future__ import annotations

from pathlib import Path

from agent_ready_completion_gate.engine import audit_repo_readiness, verify_completion_gate
from tests.unit.test_arcg_rules import _create_sample_repo


def test_property_readiness_score_bounded_0_to_100(tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    r_empty = audit_repo_readiness(empty)
    assert 0 <= r_empty.score <= 100
    assert r_empty.ready is False

    full = _create_sample_repo(tmp_path / "full")
    r_full = audit_repo_readiness(full)
    assert 0 <= r_full.score <= 100
    assert r_full.score > r_empty.score


def test_property_receipt_determinism(tmp_path: Path) -> None:
    repo = _create_sample_repo(tmp_path / "det")
    first = audit_repo_readiness(repo)
    for _ in range(5):
        nxt = audit_repo_readiness(repo)
        assert nxt.receipt_sha256 == first.receipt_sha256


def test_property_completion_gate_blocks_any_nonzero_exit() -> None:
    for field in ("tests_exit_code", "ruff_exit_code", "mypy_exit_code"):
        claim = {
            "tests_passed": 15,
            "tests_total": 15,
            "tests_exit_code": 0,
            "ruff_exit_code": 0,
            "mypy_exit_code": 0,
            "git_commit_sha": "1234567",
        }
        claim[field] = 1
        assert verify_completion_gate(claim).passed is False

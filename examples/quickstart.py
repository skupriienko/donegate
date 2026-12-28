"""Quickstart example for donegate."""

from __future__ import annotations

from pathlib import Path

from donegate import (
    audit_repo_readiness,
    compute_architect_kpis,
    verify_completion_gate,
)


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent

    readiness = audit_repo_readiness(repo_root)
    print(
        f"ready={readiness.ready} score={readiness.score} receipt={readiness.receipt_sha256[:12]}"
    )  # noqa: E501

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
    print(f"gate_passed={gate.passed} blocked={gate.blocked_reasons}")

    kpis = compute_architect_kpis(repo_root / "src")
    print(
        f"files={kpis.python_files} funcs={kpis.total_functions} "
        f"max_lines={kpis.max_function_lines} max_branches={kpis.max_branch_complexity}"
    )


if __name__ == "__main__":
    main()

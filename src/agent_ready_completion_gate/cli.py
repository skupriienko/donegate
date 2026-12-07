"""CLI entrypoint for agent-ready-completion-gate."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from .engine import (
    audit_repo_readiness,
    compute_architect_kpis,
    lint_skill_markdown,
    verify_completion_gate,
)
from .license_guard import check_license_status


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent-ready-completion-gate",
        description="OSS Agent Readiness Scorer, Proof-of-Done Gate, Skill Linter & KPI Tracker",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_repo = sub.add_parser("audit-repo", help="Audit repository agent readiness")
    p_repo.add_argument("repo_dir", type=Path)
    p_repo.add_argument("--format", choices=["json", "text"], default="json")

    p_pod = sub.add_parser("completion-gate", help="Verify Proof-of-Done completion claim JSON")
    p_pod.add_argument("claim_json", type=Path)

    p_skill = sub.add_parser("lint-skill", help="Lint SKILL.md manifest")
    p_skill.add_argument("skill_file", type=Path)

    p_kpi = sub.add_parser("architect-kpi", help="Compute AST complexity and coupling KPIs")
    p_kpi.add_argument("src_dir", type=Path)

    sub.add_parser("license", help="Check OSS Apache-2.0 license status")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run CLI and return POSIX exit code."""
    parser = _build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "audit-repo":
        repo_dir: Path = args.repo_dir
        if not repo_dir.is_dir():
            print(json.dumps({"error": f"Directory not found: {repo_dir}"}), file=sys.stderr)
            return 2
        report = audit_repo_readiness(repo_dir)
        if args.format == "json":
            print(json.dumps(report.to_dict(), indent=2))
        else:
            status = "READY" if report.ready else "NOT_READY"
            print(f"{status} score={report.score} receipt={report.receipt_sha256}")
        return 0 if report.ready else 1

    if args.command == "completion-gate":
        claim_path: Path = args.claim_json
        if not claim_path.is_file():
            print(json.dumps({"error": f"File not found: {claim_path}"}), file=sys.stderr)
            return 2
        claim = json.loads(claim_path.read_text(encoding="utf-8"))
        res = verify_completion_gate(claim)
        print(json.dumps(res.to_dict(), indent=2))
        return 0 if res.passed else 1

    if args.command == "lint-skill":
        findings = lint_skill_markdown(args.skill_file)
        out = {"valid": len(findings) == 0, "findings": [f.to_dict() for f in findings]}
        print(json.dumps(out))
        return 0 if not findings else 1

    if args.command == "architect-kpi":
        kpis = compute_architect_kpis(args.src_dir)
        print(json.dumps(kpis.to_dict(), indent=2))
        return 0

    if args.command == "license":
        print(json.dumps(check_license_status().to_dict(), indent=2))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())

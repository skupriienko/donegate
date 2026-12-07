"""Integration tests for CLI and MCP 2026-07-28 stdio server."""

from __future__ import annotations

import io
import json
from pathlib import Path

from agent_ready_completion_gate.cli import main as cli_main
from agent_ready_completion_gate.mcp_server import MCP_PROTOCOL_VERSION, serve_stdio
from tests.unit.test_arcg_rules import _create_sample_repo


def test_integration_cli_end_to_end(tmp_path: Path) -> None:
    repo = _create_sample_repo(tmp_path / "cli_repo")
    assert cli_main(["audit-repo", str(repo), "--format", "json"]) == 0
    assert cli_main(["lint-skill", str(repo / "SKILL.md")]) == 0
    assert cli_main(["architect-kpi", str(repo / "src")]) == 0
    assert cli_main(["license"]) == 0

    claim_file = tmp_path / "claim.json"
    claim_file.write_text(
        json.dumps(
            {
                "tests_passed": 15,
                "tests_total": 15,
                "tests_exit_code": 0,
                "ruff_exit_code": 0,
                "mypy_exit_code": 0,
                "git_commit_sha": "abcdef1",
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["completion-gate", str(claim_file)]) == 0


def test_integration_mcp_stdio_2026_07_28(tmp_path: Path) -> None:
    repo = _create_sample_repo(tmp_path / "mcp_repo")
    requests = [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": MCP_PROTOCOL_VERSION},
        },
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "audit_repo_readiness", "arguments": {"repo_path": str(repo)}},
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "verify_completion_gate",
                "arguments": {
                    "tests_passed": 15,
                    "tests_total": 15,
                    "tests_exit_code": 0,
                    "ruff_exit_code": 0,
                    "mypy_exit_code": 0,
                    "git_commit_sha": "abcdef1",
                },
            },
        },
    ]
    stdin_buf = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout_buf = io.StringIO()
    assert serve_stdio(stdin=stdin_buf, stdout=stdout_buf) == 0

    lines = [json.loads(line) for line in stdout_buf.getvalue().splitlines() if line.strip()]
    assert len(lines) == 5
    assert lines[0]["result"]["protocolVersion"] == MCP_PROTOCOL_VERSION
    assert len(lines[2]["result"]["tools"]) >= 4
    assert json.loads(lines[3]["result"]["content"][0]["text"])["ready"] is True
    assert json.loads(lines[4]["result"]["content"][0]["text"])["passed"] is True

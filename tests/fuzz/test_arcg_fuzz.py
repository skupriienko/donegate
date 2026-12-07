"""Fuzz tests for completion gate, AST KPI parser, and MCP 4 MiB payload guard."""

from __future__ import annotations

from pathlib import Path

from agent_ready_completion_gate.engine import compute_architect_kpis, verify_completion_gate
from agent_ready_completion_gate.mcp_server import MAX_PAYLOAD_BYTES, handle_raw_line


def test_fuzz_syntax_error_python_file_never_crashes_kpis(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    (src / "broken.py").write_text("def broken(:\n    pass\n", encoding="utf-8")
    kpis = compute_architect_kpis(src)
    assert kpis.python_files == 1
    assert kpis.total_functions == 0


def test_fuzz_completion_gate_malformed_claims() -> None:
    for bad in ({}, {"tests_passed": "15", "tests_total": None}):
        res = verify_completion_gate(bad)
        assert res.passed is False
        assert len(res.receipt_sha256) == 64


def test_fuzz_mcp_oversized_payload_guard() -> None:
    oversized = '{"jsonrpc":"2.0","id":1,"method":"ping","params":{"pad":"' + (
        "A" * (MAX_PAYLOAD_BYTES + 64)
    ) + '"}}'
    resp = handle_raw_line(oversized)
    assert resp is not None
    assert resp["error"]["code"] == -32600

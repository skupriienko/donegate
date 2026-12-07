"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for agent-ready-completion-gate."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, TextIO

from .engine import (
    audit_repo_readiness,
    compute_architect_kpis,
    lint_skill_markdown,
    verify_completion_gate,
)
from .license_guard import check_license_status

MCP_PROTOCOL_VERSION = "2026-07-28"
SERVER_NAME = "agent-ready-completion-gate-mcp"
SERVER_VERSION = "0.1.0"
MAX_PAYLOAD_BYTES = 4 * 1024 * 1024  # 4 MiB payload guard

TOOLS: list[dict[str, Any]] = [
    {
        "name": "audit_repo_readiness",
        "description": (
            "Score repository agent-readiness, doc sync, manifest hygiene, and AST KPIs."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {"repo_path": {"type": "string"}},
            "required": ["repo_path"],
        },
    },
    {
        "name": "verify_completion_gate",
        "description": "Verify Proof-of-Done completion claim against observed exit codes.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tests_passed": {"type": "integer"},
                "tests_total": {"type": "integer"},
                "tests_exit_code": {"type": "integer"},
                "ruff_exit_code": {"type": "integer"},
                "mypy_exit_code": {"type": "integer"},
                "git_commit_sha": {"type": "string"},
            },
            "required": [
                "tests_passed",
                "tests_total",
                "tests_exit_code",
                "ruff_exit_code",
                "mypy_exit_code",
                "git_commit_sha",
            ],
        },
    },
    {
        "name": "lint_skill_manifest",
        "description": "Lint a SKILL.md file for frontmatter, <4KB ceiling, and secret hygiene.",
        "inputSchema": {
            "type": "object",
            "properties": {"skill_path": {"type": "string"}},
            "required": ["skill_path"],
        },
    },
    {
        "name": "compute_architect_kpis",
        "description": "Compute AST function length, branch complexity, and import fan-out KPIs.",
        "inputSchema": {
            "type": "object",
            "properties": {"src_path": {"type": "string"}},
            "required": ["src_path"],
        },
    },
    {
        "name": "check_license_status",
        "description": "Inspect OSS Apache-2.0 license status.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _jsonrpc_result(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _tool_text_response(data: dict[str, Any], is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(data, sort_keys=True)}],
        "isError": is_error,
    }


def _dispatch_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "audit_repo_readiness":
        repo_path = arguments.get("repo_path")
        if not isinstance(repo_path, str):
            return _tool_text_response({"error": "'repo_path' string required"}, is_error=True)
        report = audit_repo_readiness(Path(repo_path))
        return _tool_text_response(report.to_dict(), is_error=not report.ready)

    if name == "verify_completion_gate":
        res = verify_completion_gate(arguments)
        return _tool_text_response(res.to_dict(), is_error=not res.passed)

    if name == "lint_skill_manifest":
        skill_path = arguments.get("skill_path")
        if not isinstance(skill_path, str):
            return _tool_text_response({"error": "'skill_path' string required"}, is_error=True)
        findings = lint_skill_markdown(Path(skill_path))
        return _tool_text_response(
            {"valid": len(findings) == 0, "findings": [f.to_dict() for f in findings]},
            is_error=len(findings) > 0,
        )

    if name == "compute_architect_kpis":
        src_path = arguments.get("src_path")
        if not isinstance(src_path, str):
            return _tool_text_response({"error": "'src_path' string required"}, is_error=True)
        kpis = compute_architect_kpis(Path(src_path))
        return _tool_text_response(kpis.to_dict())

    if name == "check_license_status":
        return _tool_text_response(check_license_status().to_dict())

    raise KeyError(name)


def handle_raw_line(raw_line: str) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request line with a 4 MiB payload guard."""
    encoded_len = len(raw_line.encode("utf-8"))
    if encoded_len > MAX_PAYLOAD_BYTES:
        return _jsonrpc_error(
            None,
            -32600,
            f"Payload exceeds 4 MiB limit ({encoded_len} bytes > {MAX_PAYLOAD_BYTES})",
        )
    try:
        req = json.loads(raw_line)
    except json.JSONDecodeError as exc:
        return _jsonrpc_error(None, -32700, f"Parse error: {exc}")

    if not isinstance(req, dict) or req.get("jsonrpc") != "2.0":
        return _jsonrpc_error(None, -32600, "Invalid JSON-RPC 2.0 request")

    req_id = req.get("id")
    method = req.get("method")
    params = req.get("params") or {}
    if not isinstance(method, str):
        return _jsonrpc_error(req_id, -32600, "Missing method name")

    if req_id is None and method.startswith("notifications/"):
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": TOOLS})

    if method == "tools/call":
        if not isinstance(params, dict):
            return _jsonrpc_error(req_id, -32602, "params must be an object")
        tool_name = params.get("name")
        arguments = params.get("arguments") or {}
        if not isinstance(tool_name, str) or not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Invalid tool name or arguments")
        try:
            res = _dispatch_tool(tool_name, arguments)
            return _jsonrpc_result(req_id, res)
        except KeyError:
            return _jsonrpc_error(req_id, -32602, f"Unknown tool: {tool_name}")

    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def serve_stdio(stdin: TextIO | None = None, stdout: TextIO | None = None) -> int:
    """Run blocking stdio JSON-RPC 2.0 loop."""
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        stripped = line.strip()
        if not stripped:
            continue
        response = handle_raw_line(stripped)
        if response is not None:
            out_stream.write(json.dumps(response, separators=(",", ":")) + "\n")
            out_stream.flush()
    return 0


def main() -> int:
    """MCP server entrypoint."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())

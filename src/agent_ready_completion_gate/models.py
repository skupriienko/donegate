"""Data models for agent-ready-completion-gate."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class Severity(StrEnum):
    """Finding severity levels."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True, slots=True)
class RuleFinding:
    """Single deterministic audit or gate finding."""

    rule_id: str
    severity: Severity
    message: str
    location: str = "repo"

    def to_dict(self) -> dict[str, Any]:
        """Serialize finding to dictionary."""
        return {
            "rule_id": self.rule_id,
            "severity": self.severity.value,
            "message": self.message,
            "location": self.location,
        }


@dataclass(frozen=True, slots=True)
class ArchitectKpiSummary:
    """AST coupling and complexity KPIs."""

    python_files: int
    total_functions: int
    max_function_lines: int
    max_branch_complexity: int
    unique_imports: int

    def to_dict(self) -> dict[str, Any]:
        """Serialize KPI summary to dictionary."""
        return {
            "python_files": self.python_files,
            "total_functions": self.total_functions,
            "max_function_lines": self.max_function_lines,
            "max_branch_complexity": self.max_branch_complexity,
            "unique_imports": self.unique_imports,
        }


@dataclass(frozen=True, slots=True)
class ReadinessReport:
    """Complete repository agent-readiness audit report."""

    ready: bool
    score: int
    kpis: ArchitectKpiSummary
    undocumented_symbols: tuple[str, ...] = field(default_factory=tuple)
    findings: tuple[RuleFinding, ...] = field(default_factory=tuple)
    receipt_sha256: str = ""
    rules_evaluated: tuple[str, ...] = field(default_factory=tuple)

    @property
    def error_count(self) -> int:
        """Count error-level findings."""
        return sum(1 for f in self.findings if f.severity == Severity.ERROR)

    def to_dict(self) -> dict[str, Any]:
        """Serialize readiness report to dictionary."""
        return {
            "ready": self.ready,
            "score": self.score,
            "error_count": self.error_count,
            "kpis": self.kpis.to_dict(),
            "undocumented_symbols": list(self.undocumented_symbols),
            "rules_evaluated": list(self.rules_evaluated),
            "findings": [f.to_dict() for f in self.findings],
            "receipt_sha256": self.receipt_sha256,
        }


@dataclass(frozen=True, slots=True)
class CompletionGateResult:
    """Result of Proof-of-Done completion gate verification."""

    passed: bool
    blocked_reasons: tuple[str, ...]
    receipt_sha256: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize completion gate result to dictionary."""
        return {
            "passed": self.passed,
            "blocked_reasons": list(self.blocked_reasons),
            "receipt_sha256": self.receipt_sha256,
        }

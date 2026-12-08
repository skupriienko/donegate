"""Consolidated OSS Agent Readiness, Proof-of-Done, Doc Sync, Skill Linter & KPI Gate."""

from __future__ import annotations

from .engine import (
    audit_manifest_hygiene,
    audit_repo_readiness,
    compute_architect_kpis,
    detect_doc_drift,
    lint_skill_markdown,
    verify_completion_gate,
)
from .license_guard import LicenseStatus, check_license_status
from .models import (
    ArchitectKpiSummary,
    CompletionGateResult,
    ReadinessReport,
    RuleFinding,
    Severity,
)

__version__ = "0.1.1"

__all__ = [
    "ArchitectKpiSummary",
    "CompletionGateResult",
    "LicenseStatus",
    "ReadinessReport",
    "RuleFinding",
    "Severity",
    "__version__",
    "audit_manifest_hygiene",
    "audit_repo_readiness",
    "check_license_status",
    "compute_architect_kpis",
    "detect_doc_drift",
    "lint_skill_markdown",
    "verify_completion_gate",
]

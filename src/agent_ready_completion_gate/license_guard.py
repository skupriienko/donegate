"""Open-source Apache-2.0 license status helper for agent-ready-completion-gate."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class LicenseStatus:
    """License evaluation result."""

    licensed: bool
    tier: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize license status to dictionary."""
        return {
            "licensed": self.licensed,
            "tier": self.tier,
            "reason": self.reason,
        }


def check_license_status() -> LicenseStatus:
    """Return OSS Apache-2.0 license status."""
    return LicenseStatus(
        licensed=True,
        tier="oss-apache-2.0",
        reason="Open-source software licensed under Apache License 2.0",
    )

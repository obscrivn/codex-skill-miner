"""Stable architecture invariants for the offline-first core."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ArchitectureContract:
    """Describe boundaries that later milestones must preserve."""

    offline_first: bool
    normalized_sessions_only: bool
    enrichment_implemented: bool


ARCHITECTURE_CONTRACT = ArchitectureContract(
    offline_first=True,
    normalized_sessions_only=True,
    enrichment_implemented=False,
)

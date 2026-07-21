"""Pure deterministic workflow canonicalization and fingerprinting."""

from __future__ import annotations

from hashlib import sha256
from typing import Iterable

from .contracts import SessionRecord, WorkflowActivity, WorkflowFingerprint


_FINGERPRINT_ALGORITHM = "activity-sequence-v1"
_FINGERPRINT_PREFIX = "sha256:"
_DELIMITER = "|"


def _extract_activities(session: SessionRecord) -> tuple[WorkflowActivity, ...]:
    """Return activities in the contract-validated event sequence order.

    ``SessionRecord`` already enforces strictly increasing event sequences, so
    iterating its event tuple preserves the sole authoritative ordering rule.
    """

    return tuple(event.activity for event in session.events)


def _collapse_adjacent_duplicates(
    activities: Iterable[WorkflowActivity],
) -> tuple[WorkflowActivity, ...]:
    """Collapse adjacent equal activities while preserving non-adjacent ones."""

    collapsed: list[WorkflowActivity] = []
    for activity in activities:
        if not collapsed or collapsed[-1] is not activity:
            collapsed.append(activity)
    return tuple(collapsed)


def _canonical_representation(activities: Iterable[WorkflowActivity]) -> str:
    """Serialize canonical activities with the fixed fingerprint delimiter."""

    return _DELIMITER.join(activity.value for activity in activities)


def _fingerprint_activities(activities: Iterable[WorkflowActivity]) -> WorkflowFingerprint:
    """Return the explainable SHA-256 fingerprint for an activity sequence."""

    collapsed = _collapse_adjacent_duplicates(activities)
    representation = _canonical_representation(collapsed)
    digest = sha256(representation.encode("utf-8")).hexdigest()
    return WorkflowFingerprint(
        fingerprint_id=f"{_FINGERPRINT_PREFIX}{digest}",
        algorithm=_FINGERPRINT_ALGORITHM,
        activities=collapsed,
        canonical_representation=representation,
        digest=digest,
    )


def fingerprint_session(session: SessionRecord) -> WorkflowFingerprint:
    """Fingerprint only canonical activities from a validated ``SessionRecord``."""

    return _fingerprint_activities(_extract_activities(session))

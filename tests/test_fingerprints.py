"""Focused Phase 3B coverage for deterministic workflow fingerprints."""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

import pytest
from pydantic import ValidationError

from codex_skill_miner.adapters import NormalizedJsonAdapter
from codex_skill_miner.contracts import WorkflowActivity
from codex_skill_miner.fingerprints import (
    _FINGERPRINT_ALGORITHM,
    _canonical_representation,
    _fingerprint_activities,
    fingerprint_session,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
FIXTURE = REPOSITORY_ROOT / "fixtures" / "sessions" / "01-success-a.json"
LOCKED_REPRESENTATION = "inspect|search|edit|targeted-test|full-test|commit"
LOCKED_DIGEST = "2966bde82b87a0654f0d187ad3c9df275ce679f338b1cbea0bcba635f271b649"


def canonical_activities() -> tuple[WorkflowActivity, ...]:
    return (
        WorkflowActivity.INSPECT,
        WorkflowActivity.SEARCH,
        WorkflowActivity.EDIT,
        WorkflowActivity.TARGETED_TEST,
        WorkflowActivity.FULL_TEST,
        WorkflowActivity.COMMIT,
    )


def test_locked_digest_uses_the_exact_utf8_canonical_string() -> None:
    digest = sha256(LOCKED_REPRESENTATION.encode("utf-8")).hexdigest()
    fingerprint = _fingerprint_activities(canonical_activities())

    assert digest == LOCKED_DIGEST
    assert fingerprint.algorithm == _FINGERPRINT_ALGORITHM
    assert fingerprint.canonical_representation == LOCKED_REPRESENTATION
    assert fingerprint.digest == LOCKED_DIGEST
    assert fingerprint.fingerprint_id == f"sha256:{LOCKED_DIGEST}"


def test_fingerprint_uses_only_activities_not_session_metadata() -> None:
    session = NormalizedJsonAdapter().load_path(FIXTURE)
    changed_at = datetime(2026, 7, 21, 12, 0, tzinfo=timezone.utc)
    changed_events = tuple(
        event.with_updates(
            occurred_at=changed_at,
            summary=f"changed {event.event_id}",
            paths=("unrelated/path.py",),
            command=("different", "command"),
            validation=(
                event.validation.with_updates(status="failed", exit_code=17)
                if event.validation is not None
                else None
            ),
        )
        for event in session.events
    )
    metadata_changed = session.with_updates(
        task_summary="Different task text.",
        task_kind="unrelated-task",
        commit_sha="a" * 40,
        started_at=changed_at,
        ended_at=changed_at,
        repository=session.repository.with_updates(
            repository_id="different-repository",
            revision="b" * 40,
            default_branch="different-branch",
        ),
        events=changed_events,
    )

    assert fingerprint_session(metadata_changed) == fingerprint_session(session)


def test_empty_activity_input_is_rejected_by_the_fingerprint_contract() -> None:
    with pytest.raises(ValidationError):
        _fingerprint_activities(())


def test_single_activity_generates_a_complete_fingerprint() -> None:
    fingerprint = _fingerprint_activities((WorkflowActivity.INSPECT,))
    digest = sha256(b"inspect").hexdigest()

    assert fingerprint.activities == (WorkflowActivity.INSPECT,)
    assert fingerprint.canonical_representation == "inspect"
    assert fingerprint.digest == digest
    assert fingerprint.fingerprint_id == f"sha256:{digest}"


def test_repeated_fingerprints_are_byte_stable() -> None:
    session = NormalizedJsonAdapter().load_path(FIXTURE)
    first = fingerprint_session(session)
    second = fingerprint_session(session)

    assert first == second
    assert first.model_dump_json() == second.model_dump_json()
    assert _canonical_representation(first.activities) == first.canonical_representation


def test_independent_python_processes_produce_identical_fingerprints() -> None:
    script = (
        "from pathlib import Path\n"
        "from codex_skill_miner.adapters import NormalizedJsonAdapter\n"
        "from codex_skill_miner.fingerprints import fingerprint_session\n"
        "session = NormalizedJsonAdapter().load_path(Path(__import__('sys').argv[1]))\n"
        "print(fingerprint_session(session).model_dump_json())\n"
    )
    command = [sys.executable, "-c", script, str(FIXTURE)]

    first = subprocess.run(command, check=True, capture_output=True, text=True, cwd=REPOSITORY_ROOT)
    second = subprocess.run(command, check=True, capture_output=True, text=True, cwd=REPOSITORY_ROOT)

    assert first.stdout == second.stdout

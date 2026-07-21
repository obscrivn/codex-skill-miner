"""Focused Phase 3B coverage for canonical activity sequences."""

from codex_skill_miner.contracts import WorkflowActivity
from pathlib import Path

from codex_skill_miner.adapters import NormalizedJsonAdapter
from codex_skill_miner.fingerprints import (
    _canonical_representation,
    _collapse_adjacent_duplicates,
    _extract_activities,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
FIXTURE = REPOSITORY_ROOT / "fixtures" / "sessions" / "05-success-singleton.json"


def test_extract_activities_preserves_the_contract_validated_event_order() -> None:
    session = NormalizedJsonAdapter().load_path(FIXTURE)

    assert _extract_activities(session) == (
        WorkflowActivity.INSPECT,
        WorkflowActivity.SEARCH,
        WorkflowActivity.EDIT,
        WorkflowActivity.SEARCH,
        WorkflowActivity.TARGETED_TEST,
        WorkflowActivity.FULL_TEST,
        WorkflowActivity.COMMIT,
    )


def test_collapse_adjacent_duplicate_activities() -> None:
    activities = (
        WorkflowActivity.INSPECT,
        WorkflowActivity.INSPECT,
        WorkflowActivity.SEARCH,
        WorkflowActivity.EDIT,
        WorkflowActivity.EDIT,
        WorkflowActivity.COMMIT,
    )

    assert _collapse_adjacent_duplicates(activities) == (
        WorkflowActivity.INSPECT,
        WorkflowActivity.SEARCH,
        WorkflowActivity.EDIT,
        WorkflowActivity.COMMIT,
    )


def test_preserve_non_adjacent_duplicate_activities() -> None:
    activities = (
        WorkflowActivity.INSPECT,
        WorkflowActivity.SEARCH,
        WorkflowActivity.INSPECT,
    )

    collapsed = _collapse_adjacent_duplicates(activities)

    assert collapsed == activities
    assert _canonical_representation(collapsed) == "inspect|search|inspect"


def test_collapse_runs_longer_than_two_activities() -> None:
    activities = (
        WorkflowActivity.INSPECT,
        WorkflowActivity.INSPECT,
        WorkflowActivity.INSPECT,
        WorkflowActivity.EDIT,
        WorkflowActivity.EDIT,
        WorkflowActivity.EDIT,
        WorkflowActivity.EDIT,
        WorkflowActivity.COMMIT,
    )

    assert _collapse_adjacent_duplicates(activities) == (
        WorkflowActivity.INSPECT,
        WorkflowActivity.EDIT,
        WorkflowActivity.COMMIT,
    )

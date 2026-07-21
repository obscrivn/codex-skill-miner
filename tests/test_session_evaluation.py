from pathlib import Path
import subprocess

import json
import pytest

from codex_skill_miner.adapters import NormalizedJsonAdapter, NormalizedSessionLoadError
from codex_skill_miner.contracts import WorkflowActivity
from codex_skill_miner.evaluation import _is_complete, _is_successful, evaluate_sessions


ROOT = Path(__file__).resolve().parents[1]


def _session():
    return NormalizedJsonAdapter().load_path(ROOT / "fixtures" / "sessions" / "01-success-a.json")


def test_unresolved_explicit_sha_prevents_success() -> None:
    assert not _is_successful(_session(), False)


def test_missing_passing_targeted_test_prevents_success() -> None:
    session = _session()
    targeted = session.events[3].with_updates(validation=session.events[3].validation.with_updates(status="failed", exit_code=1))
    changed = session.with_updates(events=session.events[:3] + (targeted,) + session.events[4:])
    assert not _is_successful(changed, True)


def test_missing_passing_full_test_prevents_success() -> None:
    session = _session()
    full = session.events[4].with_updates(validation=session.events[4].validation.with_updates(status="failed", exit_code=1))
    changed = session.with_updates(events=session.events[:4] + (full,) + session.events[5:])
    assert not _is_successful(changed, True)


@pytest.mark.parametrize("status, exit_code", [("failed", 1), ("passed", 2)])
def test_test_failure_after_final_full_test_prevents_success(status: str, exit_code: int) -> None:
    session = _session()
    after = session.events[3].with_updates(event_id="after-final-full", source_event_id="after-final-full", sequence=5, validation=session.events[3].validation.with_updates(status=status, exit_code=exit_code))
    commit = session.events[5].with_updates(sequence=6)
    changed = session.with_updates(events=session.events[:5] + (after, commit))
    assert not _is_successful(changed, True)


def test_non_commit_final_activity_prevents_success() -> None:
    session = _session()
    changed = session.with_updates(events=session.events[:-1] + (session.events[-1].with_updates(activity=WorkflowActivity.EDIT),))
    assert not _is_successful(changed, True)


def test_missing_source_event_id_is_incomplete() -> None:
    session = _session()
    changed = session.with_updates(events=(session.events[0].with_updates(source_event_id=None),) + session.events[1:])
    assert not _is_complete(changed, True)


def test_missing_test_command_is_incomplete() -> None:
    session = _session()
    changed = session.with_updates(events=session.events[:3] + (session.events[3].with_updates(command=None),) + session.events[4:])
    assert not _is_complete(changed, True)


def test_missing_validation_status_is_rejected_by_contract() -> None:
    payload = json.loads((ROOT / "fixtures" / "sessions" / "01-success-a.json").read_text())
    del payload["events"][3]["validation"]["status"]
    with pytest.raises(NormalizedSessionLoadError):
        NormalizedJsonAdapter().load_text(json.dumps(payload))


def test_missing_exit_code_is_incomplete() -> None:
    session = _session()
    changed = session.with_updates(events=session.events[:3] + (session.events[3].with_updates(validation=session.events[3].validation.with_updates(exit_code=None)),) + session.events[4:])
    assert not _is_complete(changed, True)


@pytest.mark.parametrize("resolved", [False])
def test_unresolved_or_null_linkage_is_incomplete(resolved: bool) -> None:
    assert not _is_complete(_session(), resolved)


def test_null_git_linkage_is_incomplete() -> None:
    session = _session().with_updates(git_linkage_state="no-linked-commit", commit_sha=None)
    assert not _is_complete(session, False)


def test_demo_sessions_evaluate_to_one_qualified_exact_group(tmp_path: Path) -> None:
    repo = tmp_path / "demo-repo"
    subprocess.run(["git", "clone", "--quiet", str(ROOT / "fixtures" / "demo-repo.bundle"), str(repo)], check=True)
    sessions = NormalizedJsonAdapter().load_directory(ROOT / "fixtures" / "sessions")
    result = evaluate_sessions(sessions, repo)
    groups = result["groups"]

    assert len(groups) == 4
    qualified = [group for group in groups if group["qualified"]]
    assert len(qualified) == 1
    assert qualified[0]["successful_recurrence"] == 3
    assert qualified[0]["rationale"] == ["qualified"]

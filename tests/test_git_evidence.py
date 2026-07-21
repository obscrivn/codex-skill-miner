"""Focused Phase 3A coverage for explicit Git evidence only."""

from __future__ import annotations

from pathlib import Path
import subprocess

import pytest

from codex_skill_miner.adapters import NormalizedJsonAdapter
from codex_skill_miner.git_evidence import GitEvidenceError, resolve_commit_sha, resolve_session_commit


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BUNDLE = REPOSITORY_ROOT / "fixtures" / "demo-repo.bundle"
SESSIONS = REPOSITORY_ROOT / "fixtures" / "sessions"


@pytest.fixture()
def restored_repository(tmp_path: Path) -> Path:
    repository = tmp_path / "demo-repo"
    subprocess.run(
        ["git", "clone", "--quiet", str(BUNDLE), str(repository)],
        check=True,
        capture_output=True,
        text=True,
    )
    return repository


def test_explicit_fixture_shas_resolve_in_the_prepared_bundle(restored_repository: Path) -> None:
    sessions = NormalizedJsonAdapter().load_directory(SESSIONS)
    linked_sessions = tuple(session for session in sessions if session.commit_sha is not None)

    assert len(linked_sessions) == 5
    assert all(resolve_session_commit(restored_repository, session) is True for session in linked_sessions)


def test_unknown_full_sha_is_not_resolved(restored_repository: Path) -> None:
    assert resolve_commit_sha(restored_repository, "f" * 40) is False


def test_invalid_bundle_fails_with_standard_git_error(tmp_path: Path) -> None:
    invalid_bundle = tmp_path / "invalid.bundle"
    invalid_bundle.write_text("not a Git bundle\n", encoding="utf-8")

    completed = subprocess.run(
        ["git", "clone", "--quiet", str(invalid_bundle), str(tmp_path / "destination")],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode != 0
    assert completed.stderr.strip()


def test_invalid_repository_returns_a_clear_git_evidence_error(tmp_path: Path) -> None:
    with pytest.raises(GitEvidenceError, match="could not resolve commit evidence"):
        resolve_commit_sha(tmp_path / "not-a-repository", "e0014e13b9fd03a6770027858eace1866f5ff45e")


def test_git_command_execution_failure_returns_a_clear_error(
    monkeypatch: pytest.MonkeyPatch,
    restored_repository: Path,
) -> None:
    def fail_to_start(*_args: object, **_kwargs: object) -> None:
        raise FileNotFoundError("git is unavailable")

    monkeypatch.setattr("codex_skill_miner.git_evidence.subprocess.run", fail_to_start)

    with pytest.raises(GitEvidenceError, match="could not execute Git"):
        resolve_commit_sha(restored_repository, "e0014e13b9fd03a6770027858eace1866f5ff45e")


def test_null_linkage_is_not_resolved(restored_repository: Path) -> None:
    incomplete = NormalizedJsonAdapter().load_directory(SESSIONS)[-1]

    assert incomplete.commit_sha is None
    assert resolve_session_commit(restored_repository, incomplete) is None


def test_abbreviated_sha_is_rejected_without_git_expansion(restored_repository: Path) -> None:
    with pytest.raises(ValueError, match="full 40- or 64-character"):
        resolve_commit_sha(restored_repository, "e0014e13")


def test_duplicate_explicit_commit_evidence_is_resolved_but_not_inferred(
    restored_repository: Path,
) -> None:
    first, second, *_ = NormalizedJsonAdapter().load_directory(SESSIONS)
    duplicate = second.with_updates(commit_sha=first.commit_sha)

    assert resolve_session_commit(restored_repository, first) is True
    assert resolve_session_commit(restored_repository, duplicate) is True


def test_no_linkage_is_inferred_from_other_session_fields(restored_repository: Path) -> None:
    linked_session = NormalizedJsonAdapter().load_directory(SESSIONS)[0]
    unlinked = linked_session.with_updates(
        session_id="same-repository-and-events-but-no-link",
        git_linkage_state="no-linked-commit",
        commit_sha=None,
    )

    assert resolve_session_commit(restored_repository, unlinked) is None

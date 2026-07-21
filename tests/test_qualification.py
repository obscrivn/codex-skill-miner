from pathlib import Path
import subprocess

from codex_skill_miner.adapters import NormalizedJsonAdapter
from codex_skill_miner.evaluation import _qualifies, evaluate_sessions


ROOT = Path(__file__).resolve().parents[1]


def test_evaluation_is_byte_stable_and_uses_only_approved_rationale_codes(tmp_path: Path) -> None:
    repo = tmp_path / "demo-repo"
    subprocess.run(["git", "clone", "--quiet", str(ROOT / "fixtures" / "demo-repo.bundle"), str(repo)], check=True)
    sessions = NormalizedJsonAdapter().load_directory(ROOT / "fixtures" / "sessions")
    first = evaluate_sessions(sessions, repo)
    second = evaluate_sessions(sessions, repo)

    assert first == second
    allowed = {"qualified", "insufficient-recurrence", "insufficient-success", "insufficient-completeness", "insufficient-git-evidence"}
    assert all(set(group["rationale"]) <= allowed for group in first["groups"])


def test_integer_threshold_boundaries_are_exact() -> None:
    assert _qualifies(3, 8, 9, 10)
    assert not _qualifies(3, 7, 9, 10)
    assert not _qualifies(3, 8, 8, 10)


def test_duplicate_commits_do_not_inflate_recurrence_or_hide_git_evidence(monkeypatch) -> None:
    session = NormalizedJsonAdapter().load_path(ROOT / "fixtures" / "sessions" / "01-success-a.json")
    sessions = tuple(session.with_updates(session_id=f"duplicate-{index}") for index in range(3))
    monkeypatch.setattr("codex_skill_miner.evaluation.resolve_session_commit", lambda *_args: True)

    group = evaluate_sessions(sessions, ROOT)["groups"][0]

    assert group["successful_recurrence"] == 1
    assert group["rationale"] == ["insufficient-git-evidence", "insufficient-recurrence"]


def test_failed_same_fingerprint_lowers_the_success_denominator(monkeypatch) -> None:
    session = NormalizedJsonAdapter().load_path(ROOT / "fixtures" / "sessions" / "01-success-a.json")
    full = session.events[4].with_updates(validation=session.events[4].validation.with_updates(status="failed", exit_code=1))
    failed = session.with_updates(session_id="failed-same", events=session.events[:4] + (full,) + session.events[5:])
    monkeypatch.setattr("codex_skill_miner.evaluation.resolve_session_commit", lambda *_args: True)

    group = evaluate_sessions((session, failed), ROOT)["groups"][0]
    assert group["success"] == {"numerator": 1, "denominator": 2}


def test_group_completeness_denominator_includes_incomplete_same_fingerprint(monkeypatch) -> None:
    session = NormalizedJsonAdapter().load_path(ROOT / "fixtures" / "sessions" / "01-success-a.json")
    incomplete = session.with_updates(
        session_id="incomplete-same-fingerprint",
        events=(session.events[0].with_updates(source_event_id=None),) + session.events[1:],
    )
    monkeypatch.setattr("codex_skill_miner.evaluation.resolve_session_commit", lambda *_args: True)

    group = evaluate_sessions((session, incomplete), ROOT)["groups"][0]
    assert group["completeness"] == {"numerator": 1, "denominator": 2}

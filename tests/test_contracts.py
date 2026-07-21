"""Serialization, invariants, and failure coverage for canonical contracts."""

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from codex_skill_miner import (
    CandidateSkill,
    CandidateSkillPresentation,
    GitLinkageState,
    QualificationRationale,
    QualificationStatus,
    RepositoryInfo,
    SessionRecord,
    ValidationEvidence,
    ValidationStatus,
    WorkflowActivity,
    WorkflowEvent,
    WorkflowFingerprint,
)
from codex_skill_miner.contracts import ExtensionEntry


NOW = datetime(2026, 7, 20, 12, 0, tzinfo=timezone.utc)


def extension() -> ExtensionEntry:
    return ExtensionEntry(key="codex.example", value_json='{"attempt": 1}')


def validation_evidence(evidence_id: str = "evidence-1") -> ValidationEvidence:
    return ValidationEvidence(
        evidence_id=evidence_id,
        label="targeted regression test",
        status=ValidationStatus.PASSED,
        command=("pytest", "-q", "tests/test_example.py"),
        exit_code=0,
        observed_at=NOW,
        extensions=(extension(),),
    )


def repository() -> RepositoryInfo:
    return RepositoryInfo(
        repository_id="example-repository",
        vcs="git",
        revision="a" * 40,
        default_branch="main",
        languages=("Python",),
        manifests=("pyproject.toml",),
    )


def workflow_event(sequence: int, activity: WorkflowActivity, event_id: str | None = None) -> WorkflowEvent:
    return WorkflowEvent(
        event_id=event_id or f"event-{sequence}",
        sequence=sequence,
        activity=activity,
        occurred_at=NOW,
        paths=("src/example.py",),
        validation=validation_evidence() if activity is WorkflowActivity.TARGETED_TEST else None,
    )


def session_record(**updates: object) -> SessionRecord:
    values: dict[str, object] = {
        "session_id": "session-1",
        "source": "normalized-json",
        "task_summary": "Repair an example regression.",
        "task_kind": "bug-fix",
        "repository": repository(),
        "git_linkage_state": GitLinkageState.EXPLICIT_COMMIT,
        "commit_sha": "A" * 40,
        "started_at": NOW,
        "ended_at": NOW,
        "events": (
            workflow_event(0, WorkflowActivity.INSPECT),
            workflow_event(1, WorkflowActivity.TARGETED_TEST),
            workflow_event(2, WorkflowActivity.COMMIT),
        ),
    }
    values.update(updates)
    return SessionRecord(**values)


def fingerprint() -> WorkflowFingerprint:
    return WorkflowFingerprint(
        fingerprint_id="fingerprint-1",
        algorithm="canonical-sequence-v1",
        activities=(WorkflowActivity.INSPECT, WorkflowActivity.TARGETED_TEST, WorkflowActivity.COMMIT),
        canonical_representation="inspect|targeted-test|commit",
        digest="example-digest",
    )


def candidate_skill(**updates: object) -> CandidateSkill:
    values: dict[str, object] = {
        "candidate_id": "candidate-1",
        "fingerprint": fingerprint(),
        "supporting_session_ids": ("session-1",),
        "validation_evidence": (validation_evidence(),),
        "qualification_status": QualificationStatus.UNASSESSED,
        "qualification_rationale": (QualificationRationale.UNASSESSED,),
    }
    values.update(updates)
    return CandidateSkill(**values)


def presentation() -> CandidateSkillPresentation:
    return CandidateSkillPresentation(
        candidate_id="candidate-1",
        skill_name="fix-with-regression-tests",
        description="Repair reproducible defects with targeted regression tests.",
        instructions=("Inspect the failing behavior.", "Run the focused regression test."),
    )


@pytest.mark.parametrize(
    "model",
    [
        repository(),
        validation_evidence(),
        workflow_event(0, WorkflowActivity.EDIT),
        session_record(),
        fingerprint(),
        candidate_skill(),
        presentation(),
    ],
)
def test_contracts_round_trip_through_json(model: object) -> None:
    model_type = type(model)
    restored = model_type.model_validate_json(model.model_dump_json())

    assert restored == model


@pytest.mark.parametrize(
    "model_type",
    [
        RepositoryInfo,
        ValidationEvidence,
        WorkflowEvent,
        SessionRecord,
        WorkflowFingerprint,
        CandidateSkill,
        CandidateSkillPresentation,
    ],
)
def test_contract_fields_are_documented(model_type: type[object]) -> None:
    assert all(field.description for field in model_type.model_fields.values())


def test_session_normalizes_explicit_commit_hash_case() -> None:
    assert session_record().commit_sha == "a" * 40


@pytest.mark.parametrize("commit_sha", ["a" * 39, "a" * 41, "a" * 12, " " + "a" * 40])
def test_session_rejects_nonfull_or_whitespace_commit_hash(commit_sha: str) -> None:
    with pytest.raises(ValidationError, match="full 40- or 64-character"):
        session_record(commit_sha=commit_sha)


def test_session_accepts_full_sha256() -> None:
    assert session_record(commit_sha="B" * 64).commit_sha == "b" * 64


@pytest.mark.parametrize(
    "events",
    [
        (workflow_event(1, WorkflowActivity.EDIT), workflow_event(0, WorkflowActivity.COMMIT)),
        (workflow_event(0, WorkflowActivity.EDIT), workflow_event(0, WorkflowActivity.COMMIT)),
    ],
)
def test_session_rejects_unordered_or_duplicate_event_sequences(events: tuple[WorkflowEvent, ...]) -> None:
    with pytest.raises(ValidationError, match="strictly increasing"):
        session_record(events=events)


def test_session_rejects_duplicate_event_ids() -> None:
    with pytest.raises(ValidationError, match="event IDs"):
        session_record(
            events=(
                workflow_event(0, WorkflowActivity.EDIT, "same"),
                workflow_event(1, WorkflowActivity.COMMIT, "same"),
            )
        )


def test_session_rejects_conflicting_git_linkage() -> None:
    with pytest.raises(ValidationError, match="requires commit_sha"):
        session_record(commit_sha=None)
    with pytest.raises(ValidationError, match="requires commit_sha to be null"):
        session_record(
            git_linkage_state=GitLinkageState.NO_LINKED_COMMIT,
            commit_sha="a" * 40,
        )


def test_session_allows_no_linked_commit_with_repository_metadata() -> None:
    assert (
        session_record(
            git_linkage_state=GitLinkageState.NO_LINKED_COMMIT,
            commit_sha=None,
        ).commit_sha
        is None
    )


def test_timestamps_must_be_timezone_aware() -> None:
    with pytest.raises(ValidationError, match="timezone"):
        workflow_event(0, WorkflowActivity.EDIT).with_updates(
            occurred_at=datetime(2026, 7, 20, 12, 0)
        )
    with pytest.raises(ValidationError, match="timezone"):
        validation_evidence().with_updates(observed_at=datetime(2026, 7, 20, 12, 0))


def test_invalid_activity_is_rejected() -> None:
    with pytest.raises(ValidationError):
        WorkflowEvent(event_id="event-invalid", sequence=0, activity="other")


def test_missing_required_evidence_and_empty_candidate_evidence_are_rejected() -> None:
    with pytest.raises(ValidationError):
        CandidateSkill(
            candidate_id="candidate-missing",
            fingerprint=fingerprint(),
            supporting_session_ids=("session-1",),
            qualification_status=QualificationStatus.UNASSESSED,
            qualification_rationale=(QualificationRationale.UNASSESSED,),
        )
    with pytest.raises(ValidationError):
        candidate_skill(validation_evidence=())


def test_candidate_rejects_duplicate_evidence_and_session_ids() -> None:
    with pytest.raises(ValidationError, match="supporting session IDs"):
        candidate_skill(supporting_session_ids=("session-1", "session-1"))
    with pytest.raises(ValidationError, match="evidence IDs"):
        candidate_skill(
            validation_evidence=(validation_evidence("same"), validation_evidence("same"))
        )


def test_candidate_contains_no_generated_presentation_fields() -> None:
    with pytest.raises(ValidationError, match="Extra inputs"):
        CandidateSkill(
            **candidate_skill().model_dump(),
            description="Generated prose belongs in CandidateSkillPresentation.",
        )


def test_candidate_rejects_generated_qualification_prose() -> None:
    with pytest.raises(ValidationError):
        candidate_skill(qualification_rationale=("AI says this is qualified",))


def test_collections_distinguish_unknown_from_observed_empty() -> None:
    assert RepositoryInfo(repository_id="unknown").languages is None
    assert RepositoryInfo(repository_id="empty", languages=()).languages == ()
    assert WorkflowEvent(event_id="event", sequence=0, activity=WorkflowActivity.SEARCH).paths is None
    assert WorkflowEvent(event_id="event", sequence=0, activity=WorkflowActivity.SEARCH, paths=()).paths == ()


def test_extensions_are_namespaced_immutable_and_json_safe() -> None:
    assert ExtensionEntry(key="openai.summary", value_json='["safe", 1]').key == "openai.summary"
    with pytest.raises(ValidationError, match="vendor.key"):
        ExtensionEntry(key="summary", value_json='"value"')
    with pytest.raises(ValidationError):
        ExtensionEntry(key="codex.value", value_json="{not-json}")
    extension_value = extension()
    with pytest.raises(ValidationError, match="frozen"):
        extension_value.key = "codex.changed"
    with pytest.raises(ValidationError, match="frozen"):
        extension_value.value_json = '"changed"'
    with pytest.raises(ValidationError, match="extension keys"):
        repository().with_updates(extensions=(extension(), extension()))


def test_validated_updates_preserve_invariants_and_block_unchecked_updates() -> None:
    updated = session_record().with_updates(task_kind="maintenance")
    assert updated.task_kind == "maintenance"
    with pytest.raises(ValidationError, match="full 40- or 64-character"):
        session_record().with_updates(commit_sha="short")
    with pytest.raises(TypeError, match="with_updates"):
        session_record().model_copy(update={"commit_sha": "short"})


def test_contracts_forbid_unknown_top_level_fields() -> None:
    with pytest.raises(ValidationError, match="Extra inputs"):
        RepositoryInfo(repository_id="example-repository", unexpected="value")

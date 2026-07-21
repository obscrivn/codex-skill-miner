"""Canonical, implementation-independent workflow contracts.

These frozen models describe data exchanged between future adapters, evidence
collectors, mining code, evaluators, and presentation layers. They intentionally
do not perform ingestion, Git collection, fingerprint computation, scoring,
ranking, reporting, or text generation.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from enum import Enum
import json
import re
from typing import Any, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


SCHEMA_VERSION = "1.0"
_EXTENSION_KEY = re.compile(r"^[a-z][a-z0-9-]*\.[a-z][a-z0-9-]*$")

FrozenModelT = TypeVar("FrozenModelT", bound="FrozenModel")


class FrozenModel(BaseModel):
    """Frozen base with an explicit, validation-preserving update operation."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    def with_updates(self: FrozenModelT, **updates: object) -> FrozenModelT:
        """Return a validated replacement; use instead of ``model_copy(update=...)``."""

        values = self.model_dump(mode="python", round_trip=True)
        values.update(updates)
        return type(self).model_validate(values)

    def model_copy(
        self: FrozenModelT,
        *,
        update: Mapping[str, Any] | None = None,
        deep: bool = False,
    ) -> FrozenModelT:
        """Disallow Pydantic's unchecked update path for canonical data."""

        if update:
            raise TypeError("Use with_updates(...) for validated canonical-model updates")
        return super().model_copy(deep=deep)


class ContractModel(FrozenModel):
    """Base configuration shared by every versioned canonical contract."""

    schema_version: Literal[SCHEMA_VERSION] = Field(
        default=SCHEMA_VERSION,
        description="Canonical contract version used to interpret this record.",
    )


class ExtensionEntry(FrozenModel):
    """One immutable, namespaced, JSON-safe extension value."""

    key: str = Field(
        min_length=3,
        description="Vendor-qualified extension key in lowercase vendor.key syntax.",
    )
    value_json: str = Field(
        min_length=1,
        description="Validated JSON document stored as immutable text and unable to replace canonical fields.",
    )

    @field_validator("key")
    @classmethod
    def require_vendor_namespace(cls, value: str) -> str:
        """Require a compact vendor.key namespace for extension governance."""

        if _EXTENSION_KEY.fullmatch(value) is None:
            raise ValueError("extension key must use lowercase vendor.key syntax")
        return value

    @field_validator("value_json")
    @classmethod
    def require_json_document(cls, value: str) -> str:
        """Accept JSON data without retaining mutable Python containers."""

        try:
            json.loads(value)
        except json.JSONDecodeError as error:
            raise ValueError("extension value_json must contain valid JSON") from error
        return value


class WorkflowActivity(str, Enum):
    """The complete activity vocabulary recognized by the canonical schema."""

    INSPECT = "inspect"
    SEARCH = "search"
    EDIT = "edit"
    TARGETED_TEST = "targeted-test"
    FULL_TEST = "full-test"
    COMMIT = "commit"


class ValidationStatus(str, Enum):
    """Outcome of one recorded validation action."""

    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    UNKNOWN = "unknown"


class GitLinkageState(str, Enum):
    """Whether this session has an explicit session-to-commit relationship."""

    NO_LINKED_COMMIT = "no-linked-commit"
    EXPLICIT_COMMIT = "explicit-commit"


class QualificationStatus(str, Enum):
    """Deterministic evaluator state; this contract does not calculate it."""

    UNASSESSED = "unassessed"
    QUALIFIED = "qualified"
    NOT_QUALIFIED = "not-qualified"


class QualificationRationale(str, Enum):
    """Closed deterministic rationale vocabulary, not generated explanatory prose."""

    UNASSESSED = "unassessed"
    THRESHOLDS_MET = "thresholds-met"
    THRESHOLDS_NOT_MET = "thresholds-not-met"
    INSUFFICIENT_EVIDENCE = "insufficient-evidence"


class RepositoryInfo(ContractModel):
    """Stable repository context referenced by a development session."""

    repository_id: str = Field(
        min_length=1,
        description="Stable, source-independent identifier supplied by the record producer.",
    )
    vcs: str | None = Field(default=None, description="Version-control system name when known.")
    revision: str | None = Field(
        default=None,
        description="Repository revision observed during collection when known; not a session link.",
    )
    default_branch: str | None = Field(
        default=None, description="Repository default branch when known."
    )
    remote_url: str | None = Field(
        default=None, description="Sanitized remote URL when safe and collected."
    )
    languages: tuple[str, ...] | None = Field(
        default=None,
        description="Collected languages, empty when observed empty, or null when not collected.",
    )
    manifests: tuple[str, ...] | None = Field(
        default=None,
        description="Collected manifest paths, empty when observed empty, or null when not collected.",
    )
    extensions: tuple[ExtensionEntry, ...] | None = Field(
        default=None,
        description="Collected immutable extensions, empty when observed empty, or null when absent.",
    )

    @field_validator("extensions")
    @classmethod
    def require_unique_extension_keys(
        cls, value: tuple[ExtensionEntry, ...] | None
    ) -> tuple[ExtensionEntry, ...] | None:
        _require_unique(value, "key", "extension keys")
        return value


class ValidationEvidence(ContractModel):
    """A recorded validation action and its observed result, without a success score."""

    evidence_id: str = Field(min_length=1, description="Stable identifier for this evidence record.")
    label: str = Field(min_length=1, description="Human-readable name of the validation action.")
    status: ValidationStatus = Field(
        description="Observed validation outcome without interpretation by scoring logic."
    )
    command: tuple[str, ...] | None = Field(
        default=None,
        description="Collected command arguments, empty when observed empty, or null when unavailable.",
    )
    exit_code: int | None = Field(
        default=None, ge=0, description="Process exit code when one was observed."
    )
    observed_at: datetime | None = Field(
        default=None, description="Timezone-aware observation time when known."
    )
    details: str | None = Field(
        default=None, description="Short sanitized observed detail when collected."
    )
    source: str | None = Field(
        default=None, description="Source system or artifact that supplied this evidence."
    )
    extensions: tuple[ExtensionEntry, ...] | None = Field(
        default=None,
        description="Collected immutable extensions, empty when observed empty, or null when absent.",
    )

    @field_validator("observed_at")
    @classmethod
    def require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("observed_at must include timezone information")
        return value

    @field_validator("extensions")
    @classmethod
    def require_unique_extension_keys(
        cls, value: tuple[ExtensionEntry, ...] | None
    ) -> tuple[ExtensionEntry, ...] | None:
        _require_unique(value, "key", "extension keys")
        return value


class WorkflowEvent(ContractModel):
    """One ordered, normalized activity within an AI-assisted workflow."""

    event_id: str = Field(min_length=1, description="Stable identifier for this normalized event.")
    sequence: int = Field(ge=0, description="Authoritative zero-based order in its session.")
    activity: WorkflowActivity = Field(description="Canonical activity represented by this event.")
    occurred_at: datetime | None = Field(
        default=None, description="Timezone-aware event time when supplied by the source."
    )
    summary: str | None = Field(default=None, description="Short sanitized activity description.")
    paths: tuple[str, ...] | None = Field(
        default=None,
        description="Collected paths, empty when observed empty, or null when not collected.",
    )
    command: tuple[str, ...] | None = Field(
        default=None,
        description="Collected command arguments, empty when observed empty, or null when unavailable.",
    )
    validation: ValidationEvidence | None = Field(
        default=None, description="Attached validation evidence when applicable and collected."
    )
    source_event_id: str | None = Field(
        default=None, description="Opaque source-event identifier when retained by the adapter."
    )
    extensions: tuple[ExtensionEntry, ...] | None = Field(
        default=None,
        description="Collected immutable extensions, empty when observed empty, or null when absent.",
    )

    @field_validator("occurred_at")
    @classmethod
    def require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("occurred_at must include timezone information")
        return value

    @field_validator("extensions")
    @classmethod
    def require_unique_extension_keys(
        cls, value: tuple[ExtensionEntry, ...] | None
    ) -> tuple[ExtensionEntry, ...] | None:
        _require_unique(value, "key", "extension keys")
        return value


class SessionRecord(ContractModel):
    """Complete canonical representation of one AI-assisted development session."""

    session_id: str = Field(min_length=1, description="Stable normalized-session identifier.")
    source: str = Field(min_length=1, description="Source system or adapter that produced the record.")
    task_summary: str = Field(min_length=1, description="Sanitized summary of the attempted task.")
    task_kind: str = Field(min_length=1, description="Stable task-family label from the producer.")
    repository: RepositoryInfo = Field(description="Repository context shared by session events.")
    git_linkage_state: GitLinkageState = Field(
        description="Explicit state of the sole allowed session-to-commit relationship."
    )
    commit_sha: str | None = Field(
        default=None, description="Explicit full linked commit hash, or null when no commit is linked."
    )
    started_at: datetime | None = Field(
        default=None, description="Timezone-aware session start time when known."
    )
    ended_at: datetime | None = Field(
        default=None, description="Timezone-aware session end time when known."
    )
    events: tuple[WorkflowEvent, ...] = Field(
        min_length=1, description="Events ordered solely by their unique sequence values."
    )
    extensions: tuple[ExtensionEntry, ...] | None = Field(
        default=None,
        description="Collected immutable extensions, empty when observed empty, or null when absent.",
    )

    @field_validator("commit_sha")
    @classmethod
    def validate_commit_sha(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.lower()
        if len(normalized) not in {40, 64} or any(char not in "0123456789abcdef" for char in normalized):
            raise ValueError("commit_sha must be a full 40- or 64-character hexadecimal hash")
        return normalized

    @field_validator("started_at", "ended_at")
    @classmethod
    def require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("session timestamps must include timezone information")
        return value

    @field_validator("extensions")
    @classmethod
    def require_unique_extension_keys(
        cls, value: tuple[ExtensionEntry, ...] | None
    ) -> tuple[ExtensionEntry, ...] | None:
        _require_unique(value, "key", "extension keys")
        return value

    @model_validator(mode="after")
    def validate_session_invariants(self) -> "SessionRecord":
        sequences = tuple(event.sequence for event in self.events)
        if sequences != tuple(sorted(sequences)) or len(set(sequences)) != len(sequences):
            raise ValueError("events must have unique, strictly increasing sequence values")
        _require_unique(self.events, "event_id", "event IDs")
        if self.started_at is not None and self.ended_at is not None and self.ended_at < self.started_at:
            raise ValueError("ended_at must not precede started_at")
        if self.git_linkage_state is GitLinkageState.EXPLICIT_COMMIT and self.commit_sha is None:
            raise ValueError("explicit-commit linkage requires commit_sha")
        if self.git_linkage_state is GitLinkageState.NO_LINKED_COMMIT and self.commit_sha is not None:
            raise ValueError("no-linked-commit linkage requires commit_sha to be null")
        return self


class WorkflowFingerprint(ContractModel):
    """Persisted representation of a workflow identity computed by another component."""

    fingerprint_id: str = Field(min_length=1, description="Stable persisted-fingerprint identifier.")
    algorithm: str = Field(
        min_length=1, description="Producer algorithm name/version; this model does not compute it."
    )
    activities: tuple[WorkflowActivity, ...] = Field(
        min_length=1, description="Canonical activity sequence represented by the fingerprint."
    )
    canonical_representation: str = Field(
        min_length=1, description="Stable serialized representation from the producer algorithm."
    )
    digest: str | None = Field(default=None, description="Producer-supplied digest when collected.")
    extensions: tuple[ExtensionEntry, ...] | None = Field(
        default=None,
        description="Collected immutable extensions, empty when observed empty, or null when absent.",
    )

    @field_validator("extensions")
    @classmethod
    def require_unique_extension_keys(
        cls, value: tuple[ExtensionEntry, ...] | None
    ) -> tuple[ExtensionEntry, ...] | None:
        _require_unique(value, "key", "extension keys")
        return value


class CandidateSkill(ContractModel):
    """Evidence-backed candidate state without generated presentation content."""

    candidate_id: str = Field(min_length=1, description="Stable candidate identifier.")
    fingerprint: WorkflowFingerprint = Field(description="Workflow identity represented by the candidate.")
    supporting_session_ids: tuple[str, ...] = Field(
        min_length=1, description="Distinct supporting session IDs used as evidence references."
    )
    validation_evidence: tuple[ValidationEvidence, ...] = Field(
        min_length=1, description="Distinct recorded evidence references supplied for review."
    )
    qualification_status: QualificationStatus = Field(
        description="Deterministic evaluator state; presentation content cannot alter this field."
    )
    qualification_rationale: tuple[QualificationRationale, ...] = Field(
        min_length=1,
        description="Closed deterministic rationale codes; no generated presentation is included here.",
    )
    extensions: tuple[ExtensionEntry, ...] | None = Field(
        default=None,
        description="Collected immutable extensions, empty when observed empty, or null when absent.",
    )

    @model_validator(mode="after")
    def validate_evidence_references(self) -> "CandidateSkill":
        _require_unique(self.supporting_session_ids, None, "supporting session IDs")
        _require_unique(self.validation_evidence, "evidence_id", "evidence IDs")
        _require_unique(self.extensions, "key", "extension keys")
        return self


class CandidateSkillPresentation(ContractModel):
    """Optional, non-authoritative text displayed for a separately qualified candidate."""

    candidate_id: str = Field(
        min_length=1, description="Candidate identifier this non-authoritative presentation describes."
    )
    skill_name: str | None = Field(
        default=None, description="Optional generated or curated skill name; null when not supplied."
    )
    description: str | None = Field(
        default=None, description="Optional generated or curated prose; null when not supplied."
    )
    instructions: tuple[str, ...] | None = Field(
        default=None,
        description="Optional generated instructions, empty when observed empty, or null when absent.",
    )
    extensions: tuple[ExtensionEntry, ...] | None = Field(
        default=None,
        description="Collected immutable extensions, empty when observed empty, or null when absent.",
    )

    @field_validator("extensions")
    @classmethod
    def require_unique_extension_keys(
        cls, value: tuple[ExtensionEntry, ...] | None
    ) -> tuple[ExtensionEntry, ...] | None:
        _require_unique(value, "key", "extension keys")
        return value


def _require_unique(
    values: tuple[object, ...] | None,
    attribute: str | None,
    label: str,
) -> None:
    """Reject duplicate stable identifiers in a parent collection."""

    if values is None:
        return
    identifiers = tuple(getattr(value, attribute) if attribute is not None else value for value in values)
    if len(set(identifiers)) != len(identifiers):
        raise ValueError(f"{label} must be unique within their parent collection")

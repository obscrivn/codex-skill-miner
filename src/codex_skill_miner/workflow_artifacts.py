"""Render deterministic, evidence-backed artifacts for qualified workflows."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Mapping


class WorkflowArtifactError(ValueError):
    """Raised when evaluation evidence cannot produce a workflow artifact."""


@dataclass(frozen=True)
class SupportingCommit:
    """A selected supporting session and its explicitly resolved commit."""

    session_id: str
    commit_sha: str


@dataclass(frozen=True)
class QualifiedWorkflowArtifact:
    """A direct, non-interpretive representation of one qualified group."""

    workflow_id: str
    fingerprint_id: str
    canonical_representation: str
    steps: tuple[str, ...]
    successful_recurrence: int
    success_numerator: int
    success_denominator: int
    completeness_numerator: int
    completeness_denominator: int
    supporting_sessions: tuple[str, ...]
    supporting_commits: tuple[SupportingCommit, ...]
    rationale: tuple[str, ...]

    def as_json(self) -> dict[str, object]:
        """Return the stable JSON representation written for this workflow."""

        return {
            "canonical_representation": self.canonical_representation,
            "fingerprint_id": self.fingerprint_id,
            "qualification": {
                "completeness": {
                    "denominator": self.completeness_denominator,
                    "numerator": self.completeness_numerator,
                },
                "rationale": list(self.rationale),
                "success": {
                    "denominator": self.success_denominator,
                    "numerator": self.success_numerator,
                },
                "successful_recurrence": self.successful_recurrence,
            },
            "schema_version": "1.0",
            "steps": list(self.steps),
            "supporting_commits": [
                {"commit_sha": item.commit_sha, "session_id": item.session_id}
                for item in self.supporting_commits
            ],
            "supporting_sessions": list(self.supporting_sessions),
            "workflow_id": self.workflow_id,
        }


def load_qualified_workflows(evaluation_path: Path) -> tuple[QualifiedWorkflowArtifact, ...]:
    """Load qualified workflow artifacts directly from an evaluation JSON file."""

    try:
        value: object = json.loads(evaluation_path.read_text(encoding="utf-8"))
    except OSError as error:
        raise WorkflowArtifactError(f"could not read evaluation file: {evaluation_path}") from error
    except json.JSONDecodeError as error:
        raise WorkflowArtifactError(f"evaluation file is not valid JSON: {evaluation_path}") from error
    return qualified_workflows_from_evaluation(_mapping(value, "evaluation"))


def qualified_workflows_from_evaluation(
    evaluation: Mapping[str, object],
) -> tuple[QualifiedWorkflowArtifact, ...]:
    """Transform only already-qualified evaluation groups into artifacts."""

    if evaluation.get("schema_version") != "1.0":
        raise WorkflowArtifactError("evaluation schema_version must be '1.0'")
    groups = evaluation.get("groups")
    if not isinstance(groups, list):
        raise WorkflowArtifactError("evaluation groups must be a list")

    workflows = [_workflow_from_group(_mapping(group, "evaluation group")) for group in groups if _mapping(group, "evaluation group").get("qualified") is True]
    workflow_ids = [workflow.workflow_id for workflow in workflows]
    if len(workflow_ids) != len(set(workflow_ids)):
        raise WorkflowArtifactError("qualified evaluation groups must have unique fingerprint IDs")
    return tuple(sorted(workflows, key=lambda workflow: workflow.workflow_id))


def write_workflow_artifacts(
    workflows: tuple[QualifiedWorkflowArtifact, ...], output: Path
) -> tuple[Path, ...]:
    """Write byte-stable JSON and Markdown for each qualified workflow."""

    paths: list[Path] = []
    try:
        for workflow in workflows:
            directory = output / workflow.workflow_id
            directory.mkdir(parents=True, exist_ok=True)
            json_path = directory / "workflow.json"
            markdown_path = directory / "workflow.md"
            json_path.write_text(
                json.dumps(workflow.as_json(), indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
            markdown_path.write_text(_markdown(workflow), encoding="utf-8")
            paths.extend((json_path, markdown_path))
    except OSError as error:
        detail = error.strerror or str(error)
        raise WorkflowArtifactError(f"could not write workflow artifacts to {output}: {detail}") from error
    return tuple(paths)


def _workflow_from_group(group: Mapping[str, object]) -> QualifiedWorkflowArtifact:
    fingerprint_id = _string(group.get("fingerprint_id"), "fingerprint_id")
    prefix, separator, workflow_id = fingerprint_id.partition(":")
    if prefix != "sha256" or not separator or not workflow_id:
        raise WorkflowArtifactError("fingerprint_id must use the sha256:<digest> format")
    representation = _string(group.get("canonical_representation"), "canonical_representation")
    steps = tuple(representation.split("|"))
    if not all(steps):
        raise WorkflowArtifactError("canonical_representation must contain non-empty activity steps")

    success = _mapping(group.get("success"), "success")
    completeness = _mapping(group.get("completeness"), "completeness")
    supporting = tuple(_supporting_commit(item) for item in _list(group.get("supporting_commits"), "supporting_commits"))
    return QualifiedWorkflowArtifact(
        workflow_id=workflow_id,
        fingerprint_id=fingerprint_id,
        canonical_representation=representation,
        steps=steps,
        successful_recurrence=_integer(group.get("successful_recurrence"), "successful_recurrence"),
        success_numerator=_integer(success.get("numerator"), "success.numerator"),
        success_denominator=_integer(success.get("denominator"), "success.denominator"),
        completeness_numerator=_integer(completeness.get("numerator"), "completeness.numerator"),
        completeness_denominator=_integer(completeness.get("denominator"), "completeness.denominator"),
        supporting_sessions=tuple(item.session_id for item in supporting),
        supporting_commits=supporting,
        rationale=tuple(_string(item, "rationale item") for item in _list(group.get("rationale"), "rationale")),
    )


def _supporting_commit(value: object) -> SupportingCommit:
    item = _mapping(value, "supporting commit")
    return SupportingCommit(
        session_id=_string(item.get("session_id"), "supporting commit session_id"),
        commit_sha=_string(item.get("commit_sha"), "supporting commit commit_sha"),
    )


def _markdown(workflow: QualifiedWorkflowArtifact) -> str:
    steps = "\n".join(f"{index}. `{step}`" for index, step in enumerate(workflow.steps, start=1))
    sessions = "\n".join(f"- `{session_id}`" for session_id in workflow.supporting_sessions)
    commits = "\n".join(
        f"- `{item.session_id}`: `{item.commit_sha}`" for item in workflow.supporting_commits
    )
    rationale = "\n".join(f"- `{item}`" for item in workflow.rationale)
    return (
        "# Qualified Workflow\n\n"
        "## Ordered activity steps\n\n"
        f"{steps}\n\n"
        "## Qualification metrics\n\n"
        f"- Successful recurrence: `{workflow.successful_recurrence}`\n"
        f"- Success: `{workflow.success_numerator}/{workflow.success_denominator}`\n"
        f"- Completeness: `{workflow.completeness_numerator}/{workflow.completeness_denominator}`\n\n"
        "## Supporting sessions\n\n"
        f"{sessions}\n\n"
        "## Supporting commits\n\n"
        f"{commits}\n\n"
        "## Fingerprint\n\n"
        f"- ID: `{workflow.fingerprint_id}`\n"
        f"- Canonical representation: `{workflow.canonical_representation}`\n\n"
        "## Qualification rationale\n\n"
        f"{rationale}\n\n"
        "Promotion and SKILL.md generation are not yet performed.\n"
    )


def _mapping(value: object, label: str) -> Mapping[str, object]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise WorkflowArtifactError(f"{label} must be an object")
    return value


def _list(value: object, label: str) -> list[object]:
    if not isinstance(value, list):
        raise WorkflowArtifactError(f"{label} must be a list")
    return value


def _string(value: object, label: str) -> str:
    if not isinstance(value, str):
        raise WorkflowArtifactError(f"{label} must be a string")
    return value


def _integer(value: object, label: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise WorkflowArtifactError(f"{label} must be an integer")
    return value

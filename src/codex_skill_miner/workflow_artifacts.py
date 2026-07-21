"""Render deterministic, evidence-backed artifacts for qualified workflows."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
import json
from pathlib import Path
from typing import Mapping


class WorkflowArtifactError(ValueError):
    """Raised when evaluation evidence cannot produce a workflow artifact."""


@dataclass(frozen=True)
class WorkflowPresentationContext:
    """Run-level evidence used only by deterministic HTML presentation."""

    session_count: int
    fingerprint_group_count: int
    qualified_workflow_count: int


_ACTIVITY_DETAILS = {
    "inspect": "Inspect the repository and relevant context",
    "search": "Locate the relevant code, files, or references",
    "edit": "Implement the focused change",
    "targeted-test": "Run tests focused on the changed behavior",
    "full-test": "Run the complete validation suite",
    "commit": "Commit the validated change",
}

_ACTIVITY_VISUALS = {
    "inspect": "Inspect repository",
    "search": "Locate relevant code",
    "edit": "Implement change",
    "targeted-test": "Run targeted tests",
    "full-test": "Run full test suite",
    "commit": "Commit validated result",
}

_ACTIVITY_DASHBOARD = {
    "inspect": "🔍 Inspect",
    "search": "🔎 Search",
    "edit": "✏️ Edit",
    "targeted-test": "🧪 Targeted Test",
    "full-test": "✅ Full Test",
    "commit": "📦 Commit",
}

_ACTIVITY_HERO = {
    "inspect": "🔍 Inspect Repository",
    "search": "🔎 Locate Relevant Code",
    "edit": "✏️ Implement Focused Change",
    "targeted-test": "🧪 Run Targeted Tests",
    "full-test": "✅ Run Full Validation",
    "commit": "📦 Commit Verified Change",
}

_ACTIVITY_PHASES = {
    "inspect": "Discovery",
    "search": "Discovery",
    "edit": "Implementation",
    "targeted-test": "Staged Validation",
    "full-test": "Staged Validation",
    "commit": "Finalization",
}

_TITLE_ACTIVITIES = {
    "inspect": "Inspect",
    "edit": "Edit",
    "targeted-test": "Test",
    "full-test": "Test",
    "commit": "Commit",
}

_CANONICAL_SUMMARY = (
    "This workflow inspects the repository, searches for the relevant code, "
    "implements a focused change, validates it with targeted and full tests, "
    "and commits the verified result."
)

_VALIDATION_FIRST_STEPS = (
    "inspect",
    "search",
    "edit",
    "targeted-test",
    "full-test",
    "commit",
)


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

    @property
    def title(self) -> str:
        """Return the fixed neutral title derived from the activity sequence."""

        return workflow_title(self.steps)

    @property
    def summary(self) -> str:
        """Return a concise deterministic summary of canonical activities."""

        return workflow_summary(self.steps)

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

    return qualified_workflows_from_evaluation(_load_evaluation(evaluation_path))


def load_workflow_presentation(
    evaluation_path: Path,
) -> tuple[tuple[QualifiedWorkflowArtifact, ...], WorkflowPresentationContext | None]:
    """Load qualified artifacts and run-level evidence for HTML presentation."""

    evaluation = _load_evaluation(evaluation_path)
    groups = _list(evaluation.get("groups"), "evaluation groups")
    if not all(isinstance(_mapping(group, "evaluation group").get("sessions"), list) for group in groups):
        return qualified_workflows_from_evaluation(evaluation), None
    return (
        qualified_workflows_from_evaluation(evaluation),
        WorkflowPresentationContext(
            session_count=sum(len(_list(_mapping(group, "evaluation group").get("sessions"), "sessions")) for group in groups),
            fingerprint_group_count=len(groups),
            qualified_workflow_count=sum(
                _mapping(group, "evaluation group").get("qualified") is True for group in groups
            ),
        ),
    )


def _load_evaluation(evaluation_path: Path) -> Mapping[str, object]:
    """Read the authoritative evaluation JSON once for artifact presentation."""

    try:
        value: object = json.loads(evaluation_path.read_text(encoding="utf-8"))
    except OSError as error:
        raise WorkflowArtifactError(f"could not read evaluation file: {evaluation_path}") from error
    except json.JSONDecodeError as error:
        raise WorkflowArtifactError(f"evaluation file is not valid JSON: {evaluation_path}") from error
    return _mapping(value, "evaluation")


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
    workflows: tuple[QualifiedWorkflowArtifact, ...],
    output: Path,
    presentation: WorkflowPresentationContext | None = None,
) -> tuple[Path, ...]:
    """Write byte-stable JSON, Markdown, and HTML for qualified workflows."""

    paths: list[Path] = []
    try:
        for workflow in workflows:
            directory = output / workflow.workflow_id
            directory.mkdir(parents=True, exist_ok=True)
            json_path = directory / "workflow.json"
            markdown_path = directory / "workflow.md"
            html_path = directory / "workflow.html"
            json_path.write_text(
                json.dumps(workflow.as_json(), indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
            markdown_path.write_text(_markdown(workflow), encoding="utf-8")
            html_path.write_text(_html(workflow, presentation), encoding="utf-8")
            paths.extend((json_path, markdown_path, html_path))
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


def activity_detail(activity: str) -> str:
    """Map one canonical activity to its fixed human-readable instruction."""

    return _ACTIVITY_DETAILS.get(activity, f"Unknown activity: {activity}")


def activity_visual(activity: str) -> str:
    """Map one canonical activity to its fixed compact visual label."""

    return _ACTIVITY_VISUALS.get(activity, activity_detail(activity))


def activity_dashboard(activity: str) -> str:
    """Map one canonical activity to its fixed dashboard label."""

    return _ACTIVITY_DASHBOARD.get(activity, activity_detail(activity))


def activity_phase(activity: str) -> str:
    """Map each canonical activity to its fixed engineering phase."""

    return _ACTIVITY_PHASES.get(activity, "Unclassified")


def workflow_title(steps: tuple[str, ...]) -> str:
    """Create a neutral activity-derived workflow title without domain meaning."""

    title_terms: list[str] = []
    for step in steps:
        term = _TITLE_ACTIVITIES.get(step)
        if term is not None and term not in title_terms:
            title_terms.append(term)
    if not title_terms:
        return "Canonical Activity Workflow"
    return f"{_join_title_terms(title_terms)} Workflow"


def workflow_summary(steps: tuple[str, ...]) -> str:
    """Create a deterministic plain-language summary from canonical activities."""

    if steps == ("inspect", "search", "edit", "targeted-test", "full-test", "commit"):
        return _CANONICAL_SUMMARY
    return "This workflow follows these canonical activities: " + ", ".join(activity_detail(step) for step in steps) + "."


def qualification_statement(workflow: QualifiedWorkflowArtifact) -> str:
    """Explain qualification strictly from existing recurrence and evidence values."""

    supporting_count = len(workflow.supporting_commits)
    if (
        workflow.successful_recurrence == workflow.success_numerator == workflow.success_denominator
        and workflow.success_denominator == workflow.completeness_numerator == workflow.completeness_denominator
    ):
        return (
            "Qualified because this exact workflow appeared in "
            f"{workflow.successful_recurrence} independent, complete, successful sessions linked to "
            f"{supporting_count} distinct commits."
        )
    return (
        "Qualified because this exact workflow met the approved recurrence, success, and completeness "
        f"thresholds with {supporting_count} distinct supporting commits."
    )


def technical_qualification_statement(workflow: QualifiedWorkflowArtifact) -> str:
    """Describe qualification using a concise evidence-only Markdown template."""

    return (
        "This workflow qualified because it appeared in "
        f"{workflow.successful_recurrence} independent successful sessions linked to "
        f"{len(workflow.supporting_commits)} distinct commits."
    )


def workflow_analysis(steps: tuple[str, ...]) -> str:
    """Describe a workflow using only its fixed canonical activity sequence."""

    if steps == _VALIDATION_FIRST_STEPS:
        return (
            "This is a validation-first engineering workflow: repository understanding "
            "precedes modification, targeted testing precedes full regression testing, "
            "and commit occurs only after successful validation."
        )
    return (
        "This analysis describes only the observed canonical activity sequence. It does not "
        "infer task domain, developer intent, productivity improvement, or causal benefit."
    )


def workflow_reusability_statement(workflow: QualifiedWorkflowArtifact) -> str:
    """State why a qualified exact sequence is a reusable documented workflow."""

    return (
        "This workflow is reusable as a documented, repeatable sequence because the same "
        f"ordered activities appeared in {workflow.successful_recurrence} independent, complete, "
        f"successful sessions linked to {len(workflow.supporting_commits)} distinct commits."
    )


def engineering_phases(steps: tuple[str, ...]) -> tuple[tuple[str, tuple[str, ...]], ...]:
    """Group ordered activities by the approved fixed phase mapping."""

    phases: list[tuple[str, list[str]]] = []
    for step in steps:
        phase = activity_phase(step)
        if phases and phases[-1][0] == phase:
            phases[-1][1].append(step)
        else:
            phases.append((phase, [step]))
    return tuple((phase, tuple(phase_steps)) for phase, phase_steps in phases)


def _markdown(workflow: QualifiedWorkflowArtifact) -> str:
    activities = "\n".join(
        f"{index}. `{step}`" for index, step in enumerate(workflow.steps, start=1)
    )
    sessions = "\n".join(f"- `{session_id}`" for session_id in workflow.supporting_sessions)
    commits = "\n".join(
        f"- `{item.session_id}`: `{item.commit_sha}`" for item in workflow.supporting_commits
    )
    rationale = "\n".join(f"- `{item}`" for item in workflow.rationale)
    phases = "\n".join(
        f"- **{phase}:** " + "; ".join(activity_detail(step) for step in phase_steps)
        for phase, phase_steps in engineering_phases(workflow.steps)
    )
    return (
        "# Qualified Workflow Artifact\n\n"
        "## Engineering Phases\n\n"
        f"{phases}\n\n"
        "## Ordered Activities\n\n"
        "The workflow contains the following ordered activities:\n\n"
        f"{activities}\n\n"
        "## Qualification\n\n"
        f"{technical_qualification_statement(workflow)}\n\n"
        f"- Successful recurrence: `{workflow.successful_recurrence}`\n"
        f"- Success: `{workflow.success_numerator}/{workflow.success_denominator}`\n"
        f"- Completeness: `{workflow.completeness_numerator}/{workflow.completeness_denominator}`\n"
        f"- Distinct commits: `{len(workflow.supporting_commits)}`\n\n"
        "## Evidence\n\n"
        "### Supporting sessions\n\n"
        f"{sessions}\n\n"
        "### Supporting commits\n\n"
        f"{commits}\n\n"
        "## Technical Details\n\n"
        "### Fingerprint\n\n"
        f"- ID: `{workflow.fingerprint_id}`\n"
        f"- Canonical representation: `{workflow.canonical_representation}`\n\n"
        "### Qualification rationale\n\n"
        f"{rationale}\n\n"
        "## Promotion Status\n\n"
        "SKILL.md promotion has not occurred.\n"
    )


def _html(
    workflow: QualifiedWorkflowArtifact,
    presentation: WorkflowPresentationContext | None,
) -> str:
    """Render a standalone, deterministic HTML presentation of one workflow."""

    session_items = "\n".join(f"<li><code>{escape(session)}</code></li>" for session in workflow.supporting_sessions)
    commit_items = "\n".join(
        f"<li><code>{escape(item.session_id)}</code><code>{escape(item.commit_sha)}</code></li>"
        for item in workflow.supporting_commits
    )
    rationale_items = "\n".join(f"<li><code>{escape(item)}</code></li>" for item in workflow.rationale)
    phase_cards = "\n".join(
        "<li><span>"
        f"{escape(_phase_visual_name(phase))}</span><strong>"
        + "<br>".join(escape(_ACTIVITY_HERO.get(step, activity_dashboard(step))) for step in phase_steps)
        + "</strong></li>"
        for phase, phase_steps in engineering_phases(workflow.steps)
    )
    if presentation is None:
        introduction = (
            "This report presents one evidence-backed engineering workflow qualified from "
            "canonical workflow and Git evidence."
        )
        analysis_items = (
            "<li>canonical sessions</li><li>explicit Git evidence</li>"
            "<li>deterministic normalization</li>"
        )
        hero_metrics = (
            f"<div><strong>Qualified workflows</strong><span>1</span></div>"
            f"<div><strong>Supporting commits</strong><span>{len(workflow.supporting_commits)}</span></div>"
        )
    else:
        introduction = (
            "This report summarizes the result of analyzing "
            f"{presentation.session_count} canonical engineering sessions. The miner identified "
            f"{presentation.fingerprint_group_count} exact workflow fingerprints and qualified "
            f"{presentation.qualified_workflow_count} workflow after verifying independent Git evidence, "
            "successful validation, and complete execution records."
        )
        analysis_items = (
            f"<li>{presentation.session_count} canonical sessions</li>"
            "<li>explicit Git evidence</li>"
            "<li>deterministic normalization</li>"
        )
        hero_metrics = (
            f"<div><strong>Sessions analyzed</strong><span>{presentation.session_count}</span></div>"
            f"<div><strong>Exact workflow groups</strong><span>{presentation.fingerprint_group_count}</span></div>"
            f"<div><strong>Qualified workflows</strong><span>{presentation.qualified_workflow_count}</span></div>"
            f"<div><strong>Supporting commits</strong><span>{len(workflow.supporting_commits)}</span></div>"
        )
    discovery_summary = hero_metrics.replace("</div><div>", "</div><p>↓</p><div>")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(workflow.title)} | Codex Skill Miner</title>
  <style>
    :root {{ color-scheme: light; font-family: system-ui, sans-serif; color: #172033; background: #f4f7fb; }}
    body {{ margin: 0; line-height: 1.55; }} main {{ max-width: 880px; margin: 0 auto; padding: 2rem 1rem 3rem; }}
    header, section {{ background: #fff; border: 1px solid #d8e0eb; border-radius: 12px; padding: 1.25rem; margin-top: 1rem; }}
    header {{ border-top: 5px solid #176b87; }} h1, h2, h3 {{ line-height: 1.2; margin-top: 0; }}
    .status {{ color: #0f6b3c; font-weight: 700; }} .phases {{ list-style: none; padding: 0; margin: 0; }}
    code {{ font-family: ui-monospace, monospace; }} .metrics {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: .75rem; }}
    .metrics div {{ background: #eef6f8; border-radius: 8px; padding: .75rem; }} .metrics strong, .metrics span {{ display: block; }}
    ul {{ padding-left: 1.25rem; }} .phases li, .evidence li {{ margin: .45rem 0; }} .phases span {{ display: block; }}
    .discovery {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: .75rem; }} .discovery article {{ background: #eef6f8; border-radius: 8px; padding: .9rem; }}
    .phase-flow li {{ border-left: 3px solid #176b87; padding: .6rem 0 .6rem .8rem; margin: 0 0 .75rem; }} .phase-flow strong {{ display: block; font-size: 1.05rem; }}
    .metric-flow {{ display: grid; justify-items: center; gap: .35rem; text-align: center; }} .metric-flow div {{ background: #eef6f8; border-radius: 8px; padding: .75rem 1.25rem; min-width: 14rem; }} .metric-flow strong, .metric-flow span {{ display: block; }} .metric-flow strong {{ font-size: 1.45rem; }} .metric-flow p {{ margin: 0; color: #176b87; }}
    .note {{ color: #516174; }} @media (max-width: 560px) {{ .metrics, .discovery {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <main>
    <header>
      <p class="status">Codex Skill Miner</p>
      <h1>Automatically discovered one qualified reusable engineering workflow candidate from {presentation.session_count if presentation else 1} canonical AI-assisted development sessions.</h1>
      <p>{introduction}</p>
    </header>
    <section><h2>How the workflow was discovered</h2><div class="discovery"><article><h3>Step 1: Analyze</h3><ul>{analysis_items}</ul></article><article><h3>Step 2: Discover</h3><ul><li>{presentation.fingerprint_group_count if presentation else 1} exact workflow fingerprints</li></ul></article><article><h3>Step 3: Qualify</h3><ul><li>success gates</li><li>completeness gates</li><li>distinct commit evidence</li></ul></article></div></section>
    <section><h2>Discovery Summary</h2><div class="metric-flow">{discovery_summary}</div></section>
    <section><h2>Why this matters</h2><p>Most AI-assisted engineering sessions disappear after completion. Codex Skill Miner identifies workflows that repeatedly succeed, verifies them using deterministic Git and testing evidence, and produces reusable engineering workflow artifacts instead of isolated conversations.</p></section>
    <section><h2>Qualified Engineering Workflow</h2><ul class="phases phase-flow">{phase_cards}</ul></section>
    <section><h2>Engineering Pattern</h2><p>This workflow follows a validation-first engineering approach.</p><ul><li>Repository understanding precedes modification.</li><li>Focused validation precedes full validation.</li><li>A commit occurs only after successful verification.</li></ul></section>
    <section><h2>Why It Qualified</h2><p>{escape(qualification_statement(workflow))}</p><div class="metrics"><div><strong>Success</strong><span>{workflow.success_numerator} / {workflow.success_denominator}</span></div><div><strong>Completeness</strong><span>{workflow.completeness_numerator} / {workflow.completeness_denominator}</span></div><div><strong>Distinct commits</strong><span>{len(workflow.supporting_commits)}</span></div></div></section>
    <section><h2>Reusability</h2><p>{escape(workflow_reusability_statement(workflow))}</p></section>
    <section><h2>Why deterministic qualification matters</h2><p>Deterministic qualification makes this result inspectable and reproducible: the same canonical sessions and Git evidence produce the same fingerprint, evidence metrics, rationale, and workflow artifacts.</p></section>
    <section><h2>Future Evolution</h2><p class="note">SKILL.md promotion has not occurred. Following human review, this qualified workflow artifact could provide deterministic input to future reusable-skill documentation.</p><p class="note">Optional AI enrichment was not applied. This report was generated entirely from deterministic workflow and Git evidence.</p></section>
    <section><h2>Technical appendix</h2><h3>Supporting sessions</h3><ul class="evidence">{session_items}</ul><h3>Supporting commits</h3><ul class="evidence">{commit_items}</ul><h3>Fingerprint</h3><p><code>{escape(workflow.fingerprint_id)}</code></p><h3>Canonical representation</h3><p><code>{escape(workflow.canonical_representation)}</code></p><h3>Qualification rationale</h3><ul>{rationale_items}</ul></section>
  </main>
</body>
</html>
"""


def _phase_visual_name(phase: str) -> str:
    """Use the concise fixed phase label in the human-facing phase flow."""

    return "Validation" if phase == "Staged Validation" else phase


def _join_title_terms(terms: list[str]) -> str:
    if len(terms) == 1:
        return terms[0]
    if len(terms) == 2:
        return " and ".join(terms)
    return ", ".join(terms[:-1]) + f", and {terms[-1]}"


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

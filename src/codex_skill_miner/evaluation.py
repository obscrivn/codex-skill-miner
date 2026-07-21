"""Deterministic Phase 3C workflow evaluation and exact qualification."""

from __future__ import annotations

import json
from pathlib import Path

from .contracts import SessionRecord, ValidationStatus, WorkflowActivity
from .fingerprints import fingerprint_session
from .git_evidence import resolve_session_commit


_RATIONALE_ORDER = (
    "insufficient-git-evidence",
    "insufficient-recurrence",
    "insufficient-success",
    "insufficient-completeness",
)


def _qualifies(recurrence: int, successful: int, complete: int, total: int) -> bool:
    return recurrence >= 3 and successful * 4 >= total * 3 and complete * 10 >= total * 9


def _test_passed(event: object) -> bool:
    validation = getattr(event, "validation")
    return validation is not None and validation.status is ValidationStatus.PASSED and validation.exit_code == 0


def _is_complete(session: SessionRecord, resolved: bool) -> bool:
    if not resolved or any(event.source_event_id is None for event in session.events):
        return False
    for event in session.events:
        if event.activity in {WorkflowActivity.TARGETED_TEST, WorkflowActivity.FULL_TEST}:
            if event.command is None or event.validation is None:
                return False
            if event.validation.exit_code is None:
                return False
    return True


def _is_successful(session: SessionRecord, resolved: bool) -> bool:
    if not resolved or session.events[-1].activity is not WorkflowActivity.COMMIT:
        return False
    targeted = [event for event in session.events if event.activity is WorkflowActivity.TARGETED_TEST]
    full = [event for event in session.events if event.activity is WorkflowActivity.FULL_TEST]
    if not any(_test_passed(event) for event in targeted) or not any(_test_passed(event) for event in full):
        return False
    final_full = max(event.sequence for event in full if _test_passed(event))
    return not any(
        event.sequence > final_full and event.validation is not None
        and (event.validation.status is ValidationStatus.FAILED or event.validation.exit_code not in {0, None})
        for event in session.events
        if event.activity in {WorkflowActivity.TARGETED_TEST, WorkflowActivity.FULL_TEST}
    )


def evaluate_sessions(sessions: tuple[SessionRecord, ...], repository: Path) -> dict[str, object]:
    """Evaluate exact fingerprint groups using the fixed human-approved gates."""

    groups: dict[str, dict[str, object]] = {}
    for session in sessions:
        fingerprint = fingerprint_session(session)
        resolved = resolve_session_commit(repository, session) is True
        entry = {
            "session_id": session.session_id,
            "commit_sha": session.commit_sha,
            "commit_resolved": resolved,
            "provisionally_successful": _is_successful(session, resolved),
            "complete": _is_complete(session, resolved),
        }
        group = groups.setdefault(
            fingerprint.fingerprint_id,
            {"fingerprint": fingerprint, "sessions": []},
        )
        group["sessions"].append(entry)  # type: ignore[index]

    output_groups = []
    for fingerprint_id in sorted(groups):
        group = groups[fingerprint_id]
        fingerprint = group["fingerprint"]
        entries = sorted(group["sessions"], key=lambda item: item["session_id"])  # type: ignore[index]
        supporting = []
        seen_commits: set[str] = set()
        for entry in entries:
            if entry["provisionally_successful"] and entry["commit_resolved"] and entry["commit_sha"] not in seen_commits:
                seen_commits.add(entry["commit_sha"])
                supporting.append({"session_id": entry["session_id"], "commit_sha": entry["commit_sha"]})
        successful = sum(entry["provisionally_successful"] for entry in entries)
        complete = sum(entry["complete"] for entry in entries)
        recurrence = len(supporting)
        qualifies = _qualifies(recurrence, successful, complete, len(entries))
        rationale = ["qualified"] if qualifies else [
            code for code, condition in (
                ("insufficient-git-evidence", any(not entry["commit_resolved"] for entry in entries) or (successful >= 3 and recurrence < 3)),
                ("insufficient-recurrence", recurrence < 3),
                ("insufficient-success", successful * 4 < len(entries) * 3),
                ("insufficient-completeness", complete * 10 < len(entries) * 9),
            ) if condition
        ]
        output_groups.append({
            "fingerprint_id": fingerprint_id,
            "canonical_representation": fingerprint.canonical_representation,
            "sessions": entries,
            "supporting_commits": supporting,
            "successful_recurrence": recurrence,
            "success": {"numerator": successful, "denominator": len(entries)},
            "completeness": {"numerator": complete, "denominator": len(entries)},
            "qualified": qualifies,
            "rationale": rationale,
        })
    return {"schema_version": "1.0", "groups": output_groups}


def write_evaluation(evaluation: dict[str, object], output: Path) -> Path:
    """Write stable, minimal evaluation JSON."""

    output.mkdir(parents=True, exist_ok=True)
    path = output / "evaluation.json"
    path.write_text(json.dumps(evaluation, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path

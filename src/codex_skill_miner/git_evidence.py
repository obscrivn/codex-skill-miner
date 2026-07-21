"""Resolve the sole permitted session-to-Git relationship: an explicit full SHA."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess

from .contracts import SessionRecord


_FULL_SHA = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")


class GitEvidenceError(RuntimeError):
    """Raised when local Git cannot evaluate explicit evidence."""


def resolve_commit_sha(repository: Path, commit_sha: str | None) -> bool | None:
    """Return resolution for an explicit full SHA, or ``None`` when absent.

    This deliberately accepts no timestamps, paths, branches, messages, or
    other attribution inputs. A non-full SHA is invalid evidence rather than
    a request for Git abbreviation expansion.
    """

    if commit_sha is None:
        return None
    if _FULL_SHA.fullmatch(commit_sha) is None:
        raise ValueError("commit_sha must be a lowercase full 40- or 64-character hexadecimal hash")
    try:
        completed = subprocess.run(
            ["git", "-C", str(repository), "cat-file", "-e", f"{commit_sha}^{{commit}}"],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as error:
        raise GitEvidenceError(f"could not execute Git for repository: {repository}") from error
    if completed.returncode in {0, 1}:
        return completed.returncode == 0
    detail = completed.stderr.strip() or "Git could not evaluate commit evidence"
    if completed.returncode == 128 and "Not a valid object name" in detail:
        return False
    raise GitEvidenceError(f"could not resolve commit evidence in {repository}: {detail}")


def resolve_session_commit(repository: Path, session: SessionRecord) -> bool | None:
    """Resolve only ``session.commit_sha``; no inferred linkage is attempted."""

    return resolve_commit_sha(repository, session.commit_sha)

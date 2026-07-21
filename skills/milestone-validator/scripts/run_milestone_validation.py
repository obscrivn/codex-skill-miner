#!/usr/bin/env python3
"""Run a docs/PLAN.md milestone's allowlisted validation commands and save evidence."""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


COMMANDS: dict[int, list[list[str]]] = {
    1: [
        ["uv", "sync", "--frozen", "--dev"],
        ["uv", "run", "python", "-m", "codex_skill_miner", "--help"],
        ["uv", "run", "ruff", "check", "."],
        ["uv", "run", "pytest", "-q", "tests/test_smoke.py", "tests/test_architecture_boundaries.py"],
    ],
    2: [
        ["uv", "run", "skill-miner", "validate-session", "fixtures/sessions/01-success-a.json"],
        ["uv", "run", "pytest", "-q", "tests/test_normalized_adapter.py"],
    ],
    3: [
        [
            "uv",
            "run",
            "--offline",
            "pytest",
            "-q",
            "tests/test_normalized_adapter.py",
            "tests/test_git_evidence.py",
            "tests/test_canonicalization.py",
            "tests/test_fingerprints.py",
            "tests/test_session_evaluation.py",
            "tests/test_qualification.py",
            "tests/test_mining_cli.py",
        ],
        ["uv", "run", "--offline", "skill-miner", "validate-session", "fixtures/sessions/01-success-a.json"],
        ["uv", "run", "--offline", "ruff", "check", "."],
        ["git", "diff", "--check", "--", ".", ":(exclude)docs/DEVPOST.md"],
    ],
    4: [
        [
            "uv", "run", "--offline", "skill-miner", "mine",
            "--sessions", "fixtures/sessions",
            "--repo", "fixtures/demo-repo.bundle",
            "--output", "artifacts/validation/milestone-4-mining",
        ],
        [
            "uv", "run", "--offline", "skill-miner", "write-workflows",
            "--evaluation", "artifacts/validation/milestone-4-mining/evaluation.json",
            "--output", "artifacts/validation/milestone-4-workflows",
        ],
        ["uv", "run", "--offline", "pytest", "-q", "tests/test_workflow_artifacts.py"],
        ["uv", "run", "--offline", "ruff", "check", "."],
        ["git", "diff", "--check", "--", ".", ":(exclude)docs/DEVPOST.md"],
    ],
    5: [
        ["uv", "run", "ruff", "check", "."],
        ["uv", "run", "pytest", "-q"],
        ["uv", "run", "--offline", "skill-miner", "demo", "--output", "artifacts/demo", "--check"],
        ["uv", "run", "skill-miner", "verify-demo", "artifacts/demo"],
        ["uv", "run", "skill-miner", "validate-skill", "artifacts/demo/skills/fix-with-regression-tests"],
    ],
}


def clipped(value: str, limit: int = 12_000) -> str:
    return value if len(value) <= limit else f"{value[:limit]}\n[truncated]"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("milestone", type=int, choices=sorted(COMMANDS))
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--continue-on-failure", action="store_true")
    args = parser.parse_args()

    repo = args.repo.resolve()
    if not (repo / "docs" / "PLAN.md").is_file():
        parser.error(f"docs/PLAN.md not found in {repo}")

    results: list[dict[str, object]] = []
    for command in COMMANDS[args.milestone]:
        completed = subprocess.run(command, cwd=repo, text=True, capture_output=True, check=False)
        results.append(
            {
                "command": command,
                "exit_code": completed.returncode,
                "stdout": clipped(completed.stdout),
                "stderr": clipped(completed.stderr),
            }
        )
        if completed.returncode and not args.continue_on_failure:
            break

    passed = len(results) == len(COMMANDS[args.milestone]) and all(r["exit_code"] == 0 for r in results)
    evidence = {
        "milestone": args.milestone,
        "plan": "docs/PLAN.md",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "passed": passed,
        "commands": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(evidence, indent=2) + "\n")
    print(f"{'PASS' if passed else 'FAIL'}: milestone {args.milestone}; evidence: {args.output}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())

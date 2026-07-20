---
name: milestone-validator
description: Validate, minimally repair, and report completion for a named milestone in this repository's docs/PLAN.md. Use when Codex needs to run the approved milestone checks, diagnose failures, preserve command evidence, or determine whether a milestone is ready for review; do not use to implement unrelated application features or change the plan.
---

# Milestone Validator

Validate only one requested milestone from the repository `docs/PLAN.md`. Treat the plan's commands and acceptance conditions as the source of truth.

## Scope

Perform only these activities:

- Run the allowlisted validation commands for one milestone.
- Diagnose failures in that milestone's scope.
- Make the smallest repair needed to satisfy that milestone when repair is requested or clearly included in the task.
- Re-run affected checks.
- Save command evidence and report completion status.

Do not implement later milestones, expand product scope, change qualification thresholds, add optional enrichment, alter `docs/PLAN.md` without an explicit request, install generated skills, or perform unrelated refactors.

## Validate a milestone

1. Read `docs/PLAN.md` and confirm the requested milestone number and its acceptance conditions.
2. Inspect `git status --short` before changing files. Preserve user changes outside the failing milestone.
3. Run the runner from the repository root:

   ```bash
   python3 skills/milestone-validator/scripts/run_milestone_validation.py <N> \
     --output artifacts/validation/milestone-<N>.json
   ```

4. Read the JSON evidence file. For a failure, identify the first failing allowlisted command and distinguish:
   - a missing prerequisite or environment failure;
   - a test or lint failure;
   - a missing expected artifact;
   - a failure caused by work outside the requested milestone.
5. If repair is in scope, apply the minimum focused repair, then rerun the failed command and the complete milestone runner. Do not mark success from a partial rerun.

## Completion report

Report all of the following:

- Milestone number and pass/fail status.
- Commands run and their result.
- Evidence file path.
- Files changed for a repair, if any.
- Remaining blocker, if any.
- Whether the milestone is ready for human review.

Use `PASS` only when every planned command for that milestone succeeds. Evidence is necessary but does not authorize promotion or work on the next milestone.

## Evidence runner

Use `scripts/run_milestone_validation.py` only to execute the command lists in `docs/PLAN.md` and write a JSON result. It never edits source code or repairs failures. Pass `--continue-on-failure` only when collecting all failures is more useful than fast feedback.

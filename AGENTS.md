# Repository guidance

The approved implementation and acceptance criteria are in [`docs/PLAN.md`](docs/PLAN.md).

## Foundation conventions

- Target Python 3.10 compatibility and manage the environment with `uv`.
- Keep the package in `src/codex_skill_miner/` and tests in `tests/`.
- Preserve the offline-first, evidence-before-AI boundary: do not add network or OpenAI runtime dependencies before their approved milestone.
- Keep public interfaces typed and minimal; defer session ingestion, mining, reporting, and enrichment until their planned milestones.

## Milestone validation

The repository skill source is [`skills/milestone-validator/SKILL.md`](skills/milestone-validator/SKILL.md). When validation is required, explicitly read and follow that skill. Do not duplicate its instructions here.

To make the skill available in a supported repository-local directory, copy `skills/milestone-validator` to that directory, for example:

```bash
mkdir -p .agents/skills
cp -R skills/milestone-validator .agents/skills/
```

To install it personally, copy the same directory to `${CODEX_HOME:-$HOME/.codex}/skills/`, preserving `SKILL.md`, `agents/`, and `scripts/`.

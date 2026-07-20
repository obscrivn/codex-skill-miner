# Codex Skill Miner

## Research hypothesis

Can successful AI engineering workflows be automatically discovered, validated, and promoted into reusable skills?

## MVP goal

Analyze normalized AI-assisted development sessions together with explicit Git evidence and repository metadata; identify repeated successful workflow fingerprints; and generate evidence-backed candidate Codex skills.

The core is offline-first and deterministic. Implementation is in progress.

The approved implementation plan is [docs/PLAN.md](docs/PLAN.md).

## Milestone validation skill

The repository skill source is [`skills/milestone-validator/SKILL.md`](skills/milestone-validator/SKILL.md). When validation is required, explicitly read and follow that skill.

To use it from a supported repository-local skills directory, copy the directory:

```bash
mkdir -p .agents/skills
cp -R skills/milestone-validator .agents/skills/
```

To use it as a personal Codex skill, copy it to your Codex skills directory:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R skills/milestone-validator "${CODEX_HOME:-$HOME/.codex}/skills/"
```

If your Codex setup uses another supported repository-local skills directory, copy the same `milestone-validator` directory there. Keep `SKILL.md`, `agents/`, and `scripts/` together.

# Codex Skill Miner

## Research hypothesis

Can successful AI engineering workflows be automatically discovered, validated, and promoted into reusable skills?

## MVP goal

Analyze normalized AI-assisted development sessions together with explicit Git evidence and repository metadata; identify repeated successful workflow fingerprints; and generate evidence-backed candidate Codex skills.

The core is offline-first and deterministic. Implementation is in progress.

The approved implementation plan is [docs/PLAN.md](docs/PLAN.md).

## Architecture invariants

- Core analysis will run without network access, an OpenAI API key, or an OpenAI runtime dependency.
- Normalized session data is the internal boundary; source-specific adapters remain outside the core pipeline.
- Workflow qualification and promotion are deterministic and evidence-based.
- OpenAI enrichment is deferred. If added after the deterministic report and skill generator, it may improve wording but cannot alter evidence, scoring, ranking, or promotion.

## Development setup

Use Python 3.10 or newer and `uv`:

```bash
uv sync --frozen --dev
uv run python -m codex_skill_miner --help
uv run ruff check .
uv run pytest -q tests/test_smoke.py tests/test_architecture_boundaries.py
```

Milestone 1 provides the package and CLI foundation only. Session ingestion, Git evidence, mining, reporting, and enrichment are intentionally not implemented yet.

## Current foundation status

Milestone 1 is complete: the repository has a locked `uv` environment, a typed package foundation, the `skill-miner` CLI, and automated checks for the offline-first and deferred-enrichment boundaries. Inspect those boundaries with:

```bash
uv run python -m codex_skill_miner architecture
```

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

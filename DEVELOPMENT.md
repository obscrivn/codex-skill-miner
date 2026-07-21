# Development Guide

This guide contains developer operations for Codex Skill Miner. For the
judge-facing project overview and one-command demo, start with [README.md](README.md).

## Requirements

- Python 3.10+
- [uv](https://docs.astral.sh/uv/)
- Git

The project is currently tested on macOS.

```bash
uv sync --frozen --dev
```

## CLI Commands

```bash
uv run skill-miner --help
uv run skill-miner architecture
uv run skill-miner validate-session fixtures/sessions/01-success-a.json
uv run skill-miner validate-session fixtures/sessions/01-success-a.json --json
uv run skill-miner demo --open
```

`skill-miner` without arguments shows the product overview and available
commands.

## Mine the Bundled Dataset

The six JSON files in `fixtures/sessions/` are a strict canonical dataset.
Filename order is used only for repeatable ingestion, never as analytical
evidence. The portable Git bundle supplies the explicit commit evidence.

```bash
uv run skill-miner mine \
  --sessions fixtures/sessions \
  --repo fixtures/demo-repo.bundle \
  --output artifacts/mining
```

`mine --repo` accepts either an existing Git repository directory or a `.bundle`
file. Bundle input is restored into a temporary directory for exact SHA
resolution and is never modified.

To use a restored repository directory instead:

```bash
git clone --quiet fixtures/demo-repo.bundle artifacts/demo-repo
uv run skill-miner mine \
  --sessions fixtures/sessions \
  --repo artifacts/demo-repo \
  --output artifacts/mining
```

## Write Workflow Artifacts

```bash
uv run skill-miner write-workflows \
  --evaluation artifacts/mining/evaluation.json \
  --output artifacts/workflows
```

Each qualified group writes `workflow.json`, `workflow.md`, and `workflow.html`
under a fingerprint-digest directory. `workflow.json` is authoritative;
`workflow.md` is a concise technical template; and `workflow.html` is a
deterministic human-facing presentation. Unqualified groups produce no workflow
artifact.

## Validation

```bash
uv run --offline pytest -q
uv run --offline ruff check .
python3.10 -m compileall -q src tests
git diff --check
```

The complete local suite and Python 3.10 compilation last passed with
`113 passed`.

## Canonical Model Updates

Canonical contracts are frozen. Use `with_updates(...)` to create a validated
replacement; do not use `model_copy(update=...)`.

## Repository Skills

The approved milestone process is in
[skills/milestone-validator/SKILL.md](skills/milestone-validator/SKILL.md).
Read and follow it whenever milestone validation is required. The skill can be
copied to `.agents/skills/` for repository-local use or to
`${CODEX_HOME:-$HOME/.codex}/skills/` for personal use, preserving its
contents.

The conventional-commit review skill is
[skills/commit-formatter/SKILL.md](skills/commit-formatter/SKILL.md).

## Project Scope and Plan

[docs/PLAN.md](docs/PLAN.md) is the authoritative milestone history,
acceptance criteria, risks, and deferred roadmap.

# Codex Skill Miner — MVP Plan

## Status

Approved two-day hackathon plan. Implement only the milestones below and stop at their validation boundaries for review.

## Naming and licensing

- Product: **Codex Skill Miner**
- Python package: `codex_skill_miner`
- CLI: `skill-miner`
- Demonstration skill: `fix-with-regression-tests`
- Generated skill names use lowercase letters, digits, and hyphens; are verb-led; and remain under 64 characters.
- Do not add a license during the MVP. Licensing is deferred until the repository owner selects one.

## Architecture principles

### Offline-first core

Session ingestion, Git evidence collection, fingerprinting, qualification, deterministic skill generation, and HTML reporting must work without network connectivity, an OpenAI API key, or undocumented APIs.

### Normalized schema with adapters

`SessionRecord v1` is the sole internal representation. External inputs are converted by adapters before entering analysis. Only `NormalizedJsonAdapter` is required for the MVP; a native Codex transcript adapter is a documented stretch extension.

### Deterministic recommendations

Discovery, qualification, ranking, and promotion eligibility depend only on exact workflow recurrence, provisional success rate, evidence completeness, and the thresholds in this document.

### Optional enrichment

OpenAI enrichment is a post-MVP extension point for explanations, labels, summaries, and alternative skill wording. It cannot alter fingerprints, evidence, qualification, ranking, or promotion. Do not begin enrichment work until Milestone 4 passes.

## Architecture

```text
Normalized session JSON
          ↓
NormalizedJsonAdapter
          ↓
SessionRecord v1 ────────┐
                         ├─→ Exact Git evidence join
Local Git repository ────┘
                                  ↓
                     Canonical activity sequence
                                  ↓
                   Collapse consecutive duplicates
                                  ↓
                       Exact workflow fingerprint
                                  ↓
             Recurrence + provisional success + completeness
                                  ↓
          Candidate JSON + deterministic SKILL.md + HTML report
```

Use Python 3.10, `uv`, Pydantic, Typer, Jinja2, pytest, and Ruff. Do not add a database, server, frontend framework, vector store, embedding model, or required OpenAI dependency.

## Current implementation boundary

Pydantic is a runtime dependency. The repository currently implements frozen, versioned canonical contract models only: normalized records, explicit Git-linkage state, evidence references, deterministic qualification state and closed rationale codes, immutable namespaced JSON extensions, and a separate optional candidate-presentation contract.

The contracts do not implement an adapter, fixture ingestion, Git collection, SHA resolution, fingerprint computation, duplicate collapse, success evaluation, completeness calculation, qualification, ranking, report generation, skill generation, or enrichment. In particular, `CandidateSkill` is a data contract, not a recommendation engine. Optional presentation text is deliberately separate and cannot affect evidence, qualification, ranking, or promotion.

For canonical-model changes, `None` means unknown or not collected; an empty tuple means collected and observed empty. Models are frozen; use `with_updates(...)` for a validated replacement. `model_copy(update=...)` is intentionally rejected because it bypasses Pydantic validation.

## Core contracts

### `SessionRecord v1`

Required fields are `schema_version`, `session_id`, `task_summary`, `task_kind`, `repository`, `commit_sha`, and ordered `events`.

`commit_sha` is either a full Git hash or `null`. It is the only session-to-commit relationship permitted in the MVP. Do not use timestamp attribution, path overlap, commit-message similarity, branch proximity, or fuzzy/probabilistic commit matching. A non-null SHA must resolve exactly in the analyzed repository.

### Canonical activities and fingerprints

Only these values participate in fingerprints:

- `inspect`
- `search`
- `edit`
- `targeted-test`
- `full-test`
- `commit`

Retain other event metadata as evidence, but do not add it to the fingerprint. Collapse consecutive duplicate activities before serializing the ordered sequence with a fixed delimiter and documented hash algorithm.

### Provisional success

A session is provisionally successful only when all conditions hold:

1. `commit_sha` is non-null and resolves exactly.
2. At least one `targeted-test` has exit code `0`.
3. At least one `full-test` has exit code `0`.
4. No test failure occurs after the final passing full-test.
5. The canonical sequence ends with `commit`.

This indicates test-backed committed work, not proven production correctness or developer productivity.

### Evidence completeness

A session is complete when `commit_sha` is explicitly present, every canonical activity traces to a source event, test events contain command and exit code, a non-null commit resolves with changed files, and repository metadata is collected. Candidate completeness is the percentage of exact-fingerprint sessions meeting those conditions.

## Discovery, qualification, and promotion

Sessions with identical fingerprints form one candidate group. No fuzzy clustering is used for candidate formation.

A candidate is recommended only when:

- At least three distinct provisionally successful sessions share the exact fingerprint.
- Provisional success rate is at least 75% across all sessions with that fingerprint.
- Evidence completeness is at least 90%.
- Supporting sessions reference at least three distinct commits.

Rank qualified candidates by successful recurrence descending, then provisional success rate descending, evidence completeness descending, and fingerprint ascending as the stable tie-breaker.

A candidate is promotion-eligible only when it has at least three provisionally successful sessions, a 100% provisional success rate, 100% evidence completeness, a passing `skill-miner validate-skill` result, and explicit human approval. Promotion never automatically writes to a personal Codex skill directory.

Normalized sequence similarity may display report-only near-matches at `0.70` or higher. Label each one **Near match — not qualification evidence**. Similarity must not affect candidate membership, recurrence, success rate, completeness, qualification, ranking, or promotion.

## Demo data and artifacts

Ship seven sanitized sessions: three successful training sessions with the exact fingerprint `inspect → search → edit → targeted-test → full-test → commit`; one successful held-out session; one failed near-match; one unrelated successful singleton; and one incomplete session with `commit_sha: null`.

Use a tiny deterministically generated Python repository. Fix author identity, commit dates, messages, content, and branch name so fixture commit hashes are reproducible.

The report must visibly show that three independent sessions produced the same fingerprint, each explicitly links to a distinct commit SHA, each recorded passing targeted and full tests, and the group passed every recommendation threshold. It must display the failed near-match separately.

“Passing commit” means a commit explicitly linked to a session with recorded passing test evidence; Git alone does not prove a commit passes.

```text
artifacts/demo/
├── run.json
├── candidates.json
├── evidence.json
├── report.html
└── skills/fix-with-regression-tests/
    ├── SKILL.md
    └── agents/openai.yaml
```

Core JSON artifacts must be byte-identical for identical inputs and configuration. Keep mining evidence outside the runtime skill folder.

## Milestones and validation

### 1. Foundation and design invariants

Initialize the package, CLI, lockfile, tests, README, `AGENTS.md`, naming conventions, and deferred-license statement. The README must document the architecture principles, adapter boundary, deterministic rules, judge setup, success definition, promotion distinction, and scope limits.

**Completion evidence (2026-07-20):** `uv sync --frozen --dev`, `python -m codex_skill_miner --help`, Ruff, and the two Milestone 1 test modules passed. Local validator evidence is written to the ignored `artifacts/validation/milestone-1.json`.

```bash
uv sync --frozen --dev
uv run python -m codex_skill_miner --help
uv run ruff check .
uv run pytest -q tests/test_smoke.py tests/test_architecture_boundaries.py
```

### 2. Normalized ingestion and exact Git evidence

Implement `SessionRecord v1`, `NormalizedJsonAdapter`, fixture validation, deterministic demo-repository generation, exact SHA resolution, and repository metadata collection. Tests must prove that timestamps and paths cannot create commit relationships.

```bash
uv run skill-miner validate-sessions fixtures/sessions
uv run skill-miner prepare-demo-repo --output artifacts/demo-repo
uv run pytest -q tests/test_models.py tests/test_normalized_adapter.py tests/test_git_evidence.py
```

### 3. Fingerprinting and qualification

Implement canonical vocabulary mapping, duplicate collapse, fingerprinting, provisional success, evidence completeness, deterministic qualification, and ranking. The fixture must yield exactly one recommended and promotion-eligible candidate.

```bash
uv run pytest -q tests/test_canonicalization.py tests/test_fingerprints.py tests/test_qualification.py tests/test_ranking.py
uv run skill-miner mine --sessions fixtures/sessions --repo artifacts/demo-repo --output artifacts/mining
```

### 4. Offline report and deterministic skill

Generate candidate JSON, evidence JSON, static HTML, `SKILL.md`, and `agents/openai.yaml`. Complete this milestone before considering enrichment.

```bash
uv run --offline skill-miner demo --output artifacts/demo
uv run skill-miner validate-skill artifacts/demo/skills/fix-with-regression-tests
uv run skill-miner verify-demo artifacts/demo
uv run pytest -q tests/test_report.py tests/test_skill_generation.py tests/test_offline_execution.py
```

### 5. Reproducibility and judge-ready demonstration

Add golden assertions, repeated-run comparison, judge instructions, promotion documentation, and end-to-end validation.

```bash
uv run ruff check .
uv run pytest -q
uv run --offline skill-miner demo --output artifacts/demo --check
uv run skill-miner verify-demo artifacts/demo
uv run skill-miner validate-skill artifacts/demo/skills/fix-with-regression-tests
```

All commands are repository-relative and portable. Do not use machine-specific paths or globally installed validators.

## Judge setup

```bash
uv sync --frozen --dev
uv run --offline skill-miner demo --output artifacts/demo
uv run skill-miner verify-demo artifacts/demo
```

After dependency installation, the demo must complete in under two minutes, make no network calls, require no API key, produce exactly one recommended candidate, and write `artifacts/demo/report.html`.

## Reusable skills, risks, and deferred scope

Use `AGENTS.md` for repository conventions. Do not create a development skill before a workflow repeats. Generate candidates under `artifacts/`, forward-test them after Milestone 5, and promote only with explicit approval.

Main risks: synthetic fixtures can overstate quality; provisional success is a proxy; exact fingerprints reduce recall; explicit SHA requirements reduce attribution coverage; and generated skills can overfit. The MVP accepts reduced recall for determinism and auditability.

Assume one repository per session, ordered events, full SHA or null, local Git, Python 3.10+, sanitized inputs, and test commands treated only as data.

Explicitly defer native Codex transcript ingestion, OpenAI enrichment, arbitrary transcript import, fuzzy commit attribution, fuzzy qualification clustering, hosted services, databases, automatic skill installation, production telemetry, causal productivity research, and license selection.

# Codex Skill Miner

## Project Overview

Codex Skill Miner is an offline-first research MVP for representing AI-assisted engineering sessions as deterministic, versioned contracts. The repository currently provides the package foundation, CLI foundation, and canonical data boundary that later workflow analysis will consume. It does not yet ingest sessions, inspect Git repositories, mine workflows, or generate reports.

The approved implementation plan is [docs/PLAN.md](docs/PLAN.md).

## Research Hypothesis

Can successful AI engineering workflows be automatically discovered,
validated, and promoted into reusable skills?

The MVP investigates that question by first making workflow evidence explicit,
auditable, and independent of any model-generated wording.

## Architecture Overview

The implemented contract layer establishes these boundaries:

- **Offline-first core:** the package has no network or OpenAI runtime
  dependency. Pydantic is the runtime dependency used for validation.
- **Evidence before AI:** session, validation, repository, and candidate
  evidence are modeled separately from optional presentation text.
- **Deterministic workflow mining:** the future pipeline is constrained to
  deterministic inputs and rules. No mining or scoring algorithm is currently
  implemented.
- **Optional AI enrichment:** generated names, descriptions, and instructions
  belong to a separate presentation contract. They cannot modify canonical
  evidence, qualification state, ranking, or promotion.

Canonical models are frozen and versioned. `None` means unknown or not
collected; an empty tuple means collected and observed empty. Extensions use
immutable, validated JSON documents identified by lowercase `vendor.key`
namespaces, so they cannot replace canonical fields.

## Repository Structure

```text
src/codex_skill_miner/  Package, CLI foundation, and canonical contracts
tests/                  Contract, smoke, and boundary tests
docs/PLAN.md            Approved hackathon plan and milestone criteria
docs/devlog/            Completed engineering retrospective entries
skills/                 Repository-local Codex skills
  milestone-validator/  Milestone validation process
  commit-formatter/     Conventional-commit review guidance
```

## Current Milestone Status

**Completed**

- Milestone 1 foundation: Python package layout, locked `uv` environment, CLI
  foundation, repository guidance, and offline/deferred-enrichment boundaries.
- Canonical contract preparation: frozen Pydantic contracts for repositories,
  sessions, events, validation evidence, workflow fingerprints, candidate
  qualification state, and optional candidate presentation.
- Contract integrity checks for ordering, full SHA validation, explicit Git
  linkage, identifier uniqueness, timezone-aware timestamps, missingness, and
  extension namespaces.

**In progress**

- Milestone 2 preparation is limited to its public contract boundary. The
  milestone itself is not complete because it has no normalized JSON adapter,
  fixtures, Git evidence collection, or exact SHA resolution yet.

**Planned**

- Deterministic fingerprint computation, qualification, ranking, offline
  artifacts, reports, deterministic skill generation, and optional enrichment
  remain future milestones.

## Implemented Features

- `SessionRecord` with sequence as the sole authoritative event-order rule.
- Canonical activity vocabulary: `inspect`, `search`, `edit`,
  `targeted-test`, `full-test`, and `commit`.
- Strict full SHA-1/SHA-256 validation with lowercase normalization and an
  explicit session-to-commit linkage state.
- Evidence-only `ValidationEvidence` records with no success score.
- `WorkflowFingerprint` as persisted representation only; it does not compute
  fingerprints.
- Evidence-backed `CandidateSkill` records with closed qualification status and
  rationale codes.
- Separate optional `CandidateSkillPresentation` records for non-authoritative
  generated or curated text.
- Validated model replacement through `with_updates(...)`; unchecked
  `model_copy(update=...)` is rejected.

## Deferred Features

The following are not implemented:

- Source adapters, including normalized JSON ingestion and native Codex
  transcript ingestion.
- Fixtures, demo repository construction, Git metadata collection, and SHA
  resolution.
- Activity canonicalization, duplicate collapse, fingerprint computation,
  success evaluation, evidence completeness, qualification, and ranking.
- Candidate JSON, HTML reports, `SKILL.md` generation, skill validation, and
  promotion workflows.
- OpenAI API integration, semantic enrichment, hosted services, databases,
  and automatic skill installation.

## Development Workflow

Use Python 3.10 or newer and `uv`:

```bash
uv sync --frozen --dev
uv run python -m codex_skill_miner --help
uv run python -m codex_skill_miner architecture
```

When modifying a frozen canonical model, use `with_updates(...)` to create a
validated replacement. Do not use `model_copy(update=...)`.

The approved milestone process is in
[skills/milestone-validator/SKILL.md](skills/milestone-validator/SKILL.md).
Read and follow that skill whenever milestone validation is required. It can be
copied to `.agents/skills/` for repository-local use or to
`${CODEX_HOME:-$HOME/.codex}/skills/` for personal use, preserving its contents.

## Collaboration with Codex

Codex accelerated implementation by drafting the package and contract code,
adding focused tests, and running repeatable lint, test, compatibility, and
diff checks. It also proposed alternatives for contract boundaries, including
separating candidate presentation from evidence and using explicit Git linkage
instead of inferred relationships.

Validation and review were automated through the repository test suite, Ruff,
Python 3.10 compilation checks, `git diff --check`, and the repository-local
milestone-validator skill. These checks provide evidence; they do not make
product or promotion decisions.

**Human decisions** set the research scope, offline-first and evidence-before-AI boundaries, deterministic qualification policy, explicit SHA-only linkage rule, and the requirement for human approval before promotion.

**Codex recommendations** included the Pydantic contract structure, immutable
extension representation, closed qualification rationale vocabulary, and a
validated update method for frozen models.

**Joint engineering decisions** accepted the separation between canonical
candidate data and optional presentation text, the `None` versus empty-tuple
missingness convention, and the focused validation workflow. Human approval is
required for changes that affect project scope, thresholds, or promotion.

## Validation

The current completed contract and foundation checks are:

```bash
uv run ruff check .
uv run pytest -q tests/test_contracts.py tests/test_smoke.py tests/test_architecture_boundaries.py
python3.10 -m compileall -q src tests
git diff --check
```

The latest focused run passed Ruff, Python 3.10 compilation, and `git diff
--check`; the test command reported `39 passed`.

## Running the Project

The current executable surface is the CLI foundation and architecture summary:

```bash
uv sync --frozen --dev
uv run skill-miner --help
uv run skill-miner architecture
```

There is no session-analysis or demo command yet.

## Next Milestone

The next planned work is Milestone 2: a normalized JSON adapter, sanitized
fixtures, deterministic demo-repository generation, explicit SHA resolution,
and repository metadata collection. These capabilities are planned, not
implemented.

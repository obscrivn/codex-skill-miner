# Codex Skill Miner

## Project Overview

Codex Skill Miner is an offline-first research MVP for representing
AI-assisted engineering sessions as deterministic, versioned contracts. The
repository currently provides the package foundation, canonical data boundary,
and a strict normalized-JSON loader for one session at a time. It does not yet
collect Git evidence, mine workflows, or generate reports.

The approved implementation plan is [docs/PLAN.md](docs/PLAN.md).

## Research Hypothesis

Can successful AI engineering workflows be automatically discovered,
validated, and promoted into reusable skills?

The MVP investigates that question by making workflow evidence explicit,
auditable, and independent of model-generated wording before analysis begins.

## Architecture Overview

The implemented boundaries are:

- **Offline-first core:** the package has no network or OpenAI runtime
  dependency. Pydantic is used for runtime contract validation.
- **Evidence before AI:** sessions, validation evidence, repository context,
  and candidate qualification are separate from optional presentation text.
- **Deterministic workflow mining:** future analysis is constrained to
  deterministic inputs and rules. No mining, scoring, or ranking algorithm is
  implemented.
- **Optional AI enrichment:** names, descriptions, and instructions belong to
  a separate presentation contract and cannot modify canonical evidence,
  qualification, ranking, or promotion.

Canonical models are frozen and versioned. `None` means unknown or not
collected; an empty tuple means collected and observed empty. Extensions use
immutable validated JSON documents with lowercase `vendor.key` namespaces.

## Repository Structure

```text
src/codex_skill_miner/  Package, CLI, adapters, and canonical contracts
fixtures/sessions/      Canonical normalized JSON session fixture
tests/                  Contract, adapter, smoke, and boundary tests
docs/PLAN.md            Approved hackathon plan and milestone criteria
docs/devlog/            Completed engineering retrospective entries
skills/                 Repository-local Codex skills
  milestone-validator/  Milestone validation process
  commit-formatter/     Conventional-commit review guidance
```

## Current Milestone Status

**Completed**

- Milestone 1 foundation: package layout, locked `uv` environment, CLI
  foundation, repository guidance, and offline/deferred-enrichment boundaries.
- Milestone 2 Phase 1: frozen Pydantic canonical workflow contracts and their
  integrity checks.
- Milestone 2 Phase 2: one canonical normalized JSON fixture, the
  `NormalizedJsonAdapter`, the `validate-session` CLI command, and adapter
  validation tests.

**In Progress**

- No additional implementation phase is currently active.

**Planned**

- Deterministic fingerprinting, qualification, ranking, offline artifacts,
  reports, deterministic skill generation, and optional enrichment remain
  future work.

## Implemented Features

- Frozen `SessionRecord` contracts with sequence as the sole authoritative
  event-order rule.
- Canonical activity vocabulary: `inspect`, `search`, `edit`,
  `targeted-test`, `full-test`, and `commit`.
- Strict full SHA-1/SHA-256 validation, lowercase normalization, and explicit
  session-to-commit linkage state.
- Evidence-only `ValidationEvidence` records with no success score.
- `WorkflowFingerprint` as a persisted representation; it does not compute
  fingerprints.
- Evidence-backed `CandidateSkill` records with closed qualification status and
  rationale codes, plus separate non-authoritative presentation records.
- Validated model replacement through `with_updates(...)`; unchecked
  `model_copy(update=...)` is rejected.
- `NormalizedJsonAdapter` loading a single JSON object directly into
  `SessionRecord`, with no inference or transformation.
- `skill-miner validate-session` validation summary, with optional canonical JSON output.

## Deferred Features

The following are not implemented:

- Native Codex transcript ingestion and other source adapters.
- Additional fixtures, demo repository construction, Git metadata collection,
  and SHA resolution.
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
uv run skill-miner --help
uv run skill-miner architecture
uv run skill-miner validate-session fixtures/sessions/canonical-session.json
uv run skill-miner validate-session fixtures/sessions/canonical-session.json --json
```

When modifying a frozen canonical model, use `with_updates(...)` to create a
validated replacement. Do not use `model_copy(update=...)`.

The approved milestone process is in
[skills/milestone-validator/SKILL.md](skills/milestone-validator/SKILL.md).
Read and follow that skill whenever milestone validation is required. It can be
copied to `.agents/skills/` for repository-local use or to
`${CODEX_HOME:-$HOME/.codex}/skills/` for personal use, preserving its contents.

## Collaboration with Codex

Codex accelerated implementation by drafting the package, contract, adapter,
and test code, and by running repeatable lint, test, compatibility, and diff
checks. It proposed alternatives for contract boundaries, including separating
candidate presentation from evidence and using explicit Git linkage instead of
inferred relationships.

Validation and review were automated through the repository test suite, Ruff,
Python 3.10 compilation checks, `git diff --check`, and the repository-local
milestone-validator skill. These checks provide evidence; they do not make
product or promotion decisions.

**Human decisions** set the research scope, offline-first and evidence-before-AI
boundaries, deterministic qualification policy, explicit SHA-only linkage rule,
and the requirement for human approval before promotion.

**Codex recommendations** included the Pydantic contract structure, immutable
extension representation, closed qualification rationale vocabulary, validated
updates for frozen models, and a strict adapter with no attribution inference.

**Joint engineering decisions** accepted the separation between canonical
candidate data and optional presentation text, the `None` versus empty-tuple
missingness convention, and the focused normalized JSON ingestion workflow.
Human approval is required for changes that affect project scope, thresholds,
or promotion.

## Validation

Run the completed contract and normalized-ingestion checks with:

```bash
uv run ruff check .
uv run pytest -q tests/test_normalized_adapter.py tests/test_contracts.py tests/test_smoke.py tests/test_architecture_boundaries.py
uv run skill-miner validate-session fixtures/sessions/canonical-session.json
python3.10 -m compileall -q src tests
git diff --check
```

The latest focused run passed Ruff, Python 3.10 compilation, and `git diff
--check`; the test command reported `45 passed`.

## Running the Project

Validate and load the included canonical fixture:

```bash
uv sync --frozen --dev
uv run skill-miner validate-session fixtures/sessions/canonical-session.json
```

The command prints a concise validation summary by default. Add `--json` to
print the full validated canonical JSON. There is no multi-session analysis or
demo command yet.

## Next Milestone

The next planned work is Milestone 3: deterministic fingerprinting and
qualification. Git evidence collection, additional fixtures, and
demo-repository generation remain deferred pending an approved plan revision.
None of these capabilities are implemented.

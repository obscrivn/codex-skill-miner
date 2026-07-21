# 🤖 Codex Skill Miner

Deterministically discover, qualify, and document reusable AI engineering
workflows from validated Codex sessions and explicit Git evidence.

## Built With

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-Package%20Manager-6E56CF)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)
![Typer](https://img.shields.io/badge/Typer-CLI-009688)
![Git](https://img.shields.io/badge/Git-Evidence-F05032?logo=git&logoColor=white)
![JSON](https://img.shields.io/badge/JSON-Canonical%20Contracts-000000?logo=json)
![Pytest](https://img.shields.io/badge/Pytest-Tested-0A9EDC?logo=pytest&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-Linting-D7FF64)
![OpenAI](https://img.shields.io/badge/OpenAI-Codex-412991?logo=openai&logoColor=white)
![GPT-5.6](https://img.shields.io/badge/GPT--5.6-AI%20Collaboration-10A37F)

```mermaid
flowchart LR
    A[Canonical Sessions] --> B[Git Evidence]
    B --> C[Workflow Fingerprints]
    C --> D[Exact Grouping]
    D --> E[Qualification]
    E --> F[Qualified Workflow]
    F --> G[workflow.json]
    F --> H[workflow.md]
    H -. Future .-> I[Reusable AI Skill]
```

## Project Overview

Codex Skill Miner is an offline-first research MVP for representing
AI-assisted engineering sessions as deterministic, versioned contracts. The
repository currently provides the package foundation, canonical data boundary,
strict normalized-JSON loading for individual records and lexical datasets,
exact explicit-SHA Git evidence resolution, and deterministic workflow
fingerprints, exact workflow evaluation, and deterministic qualification. It does not generate reports.

The approved implementation plan is [docs/PLAN.md](docs/PLAN.md).

## Research Hypothesis

Can successful AI engineering workflows be automatically discovered,
validated, and promoted into reusable skills?

The MVP investigates that question by making workflow evidence explicit,
auditable, and independent of model-generated wording before analysis begins.

## Architecture Overview

```mermaid
flowchart TD
    A[Canonical AI Engineering Sessions] --> B[Validate Canonical Contracts]
    B --> C[Resolve Explicit Git Evidence]
    C --> D[Generate Deterministic Workflow Fingerprints]
    D --> E[Group Exact Workflow Matches]
    E --> F[Apply Evidence-Backed Qualification Gates]
    F --> G{Qualified?}

    G -- Yes --> H[Generate workflow.json]
    H --> I[Generate workflow.md]
    I --> J[Qualified Workflow Artifact]

    G -- No --> K[Retain Unqualified Group with Rationale]

    J --> L[Future: Generate Reusable SKILL.md]

    M[Optional GPT-5.6 Enrichment] -. Presentation only .-> L

    classDef future stroke-dasharray: 5 5;
    class L,M future;
```

The implemented boundaries are:

- **Offline-first core:** the package has no network or OpenAI runtime
  dependency. Pydantic is used for runtime contract validation.
- **Evidence before AI:** sessions, validation evidence, repository context,
  and candidate qualification are separate from optional presentation text.
- **Deterministic workflow mining:** canonical activity sequences are collapsed
  only when duplicates are adjacent, serialized with `|`, and fingerprinted
  with SHA-256, then evaluated and grouped exactly using fixed policy gates.
  No ranking or similarity algorithm is implemented.
- **Optional AI enrichment:** names, descriptions, and instructions belong to
  a separate presentation contract and cannot modify canonical evidence,
  qualification, ranking, or promotion.

Canonical models are frozen and versioned. `None` means unknown or not
collected; an empty tuple means collected and observed empty. Extensions use
immutable validated JSON documents with lowercase `vendor.key` namespaces.

## AI Assistance Statement

OpenAI Codex and GPT-5.6 were used during planning, implementation, review,
debugging, validation, and documentation. They are development tools for this
project, not runtime dependencies: the MVP operates offline with no OpenAI API
key.

AI-assisted collaboration included architecture exploration, implementation
planning, code generation and debugging, milestone validation, documentation
refinement, commit-message preparation, and Devpost challenge guidance.

Human responsibilities included:

- defining the research hypothesis
- approving the architecture
- establishing policies
- reviewing implementation phases
- making engineering decisions
- writing Journal summary describing each milestone, engineering decisions, collaboration and lesson learned
- approving commits and pushing to the repo



## Repository Structure

```text
src/codex_skill_miner/  Package, CLI, adapters, and canonical contracts
fixtures/sessions/      Six-file canonical normalized JSON demonstration dataset
fixtures/demo-repo.bundle  Portable Git evidence fixture
tests/                  Contract, adapter, smoke, and boundary tests
docs/PLAN.md            Approved hackathon plan and milestone criteria
docs/devlog/            Completed engineering retrospective entries
skills/                 Repository-local Codex skills
  milestone-validator/  Milestone validation process
  commit-formatter/     Conventional-commit review guidance
```

### Supported Platform

```text
Tested on macOS.

Python 3.10+
uv
Git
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
- Milestone 3 Phase 3A: portable Git bundle, six canonical session records,
  lexical dataset loading, exact explicit-SHA resolution, and focused
  no-inference tests.
- Milestone 3 Phase 3B: pure activity canonicalization and deterministic
  SHA-256 workflow fingerprints.
- Milestone 3 Phase 3C: exact grouping, fixed-gate qualification, and
  deterministic `evaluation.json` output.
- Milestone 4: deterministic JSON and Markdown artifacts for qualified exact
  workflow groups, derived directly from `evaluation.json`.

**In Progress**

- No additional implementation phase is currently active.

**Planned**

- Ranking, similarity, reports, deterministic skill generation, and optional
  enrichment remain future work.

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
  `SessionRecord`, plus lexical loading of one-record JSON files from a
  strict dataset directory. Non-JSON entries and duplicate session IDs are
  rejected. Filename order is used only for repeatable ingestion and output,
  never as analytical evidence.
- `skill-miner validate-session` validation summary, with optional canonical JSON output.
- A portable Git bundle and an exact full-SHA resolver using local,
  argument-safe `git cat-file -e <sha>^{commit}` calls. Null links remain
  unresolved, and timestamps, paths, branches, and messages are never used
  to infer a commit.
- Pure fingerprint functions using only contract-validated event activities:
  adjacent duplicate collapse, `|` serialization, SHA-256 digest, and an
  explainable `WorkflowFingerprint` with algorithm and `sha256:` identifier.
- Exact fingerprint grouping, provisional-success and boolean-completeness
  evaluation, fixed integer qualification gates, and `skill-miner mine`.
- `skill-miner write-workflows`, which reads `evaluation.json` and writes
  byte-stable `workflow.json` and `workflow.md` artifacts only for qualified
  groups. Ordered steps are derived directly from the canonical
  representation; no names, descriptions, ranking, similarity, promotion, or
  AI content is generated.

## Deferred Features

The following are not implemented:

- Native Codex transcript ingestion and other source adapters.
- Demo repository construction, changed-file or repository-metadata
  collection, and Git attribution beyond an explicit full SHA.
- Ranking, similarity, promotion eligibility, reports, and skill generation.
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
uv run skill-miner validate-session fixtures/sessions/01-success-a.json
uv run skill-miner validate-session fixtures/sessions/01-success-a.json --json
uv run skill-miner mine \
  --sessions fixtures/sessions \
  --repo fixtures/demo-repo.bundle \
  --output artifacts/mining
uv run skill-miner write-workflows \
  --evaluation artifacts/mining/evaluation.json \
  --output artifacts/workflows
```

`mine --repo` accepts either an existing Git repository directory or a portable
`.bundle` file. A bundle is restored into a temporary directory for exact SHA
resolution and then cleaned up; the bundle itself is never modified.

Running `skill-miner` with no arguments prints a concise product overview and
the available commands.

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
uv run --offline ruff check .
uv run --offline pytest -q tests/test_normalized_adapter.py tests/test_git_evidence.py tests/test_canonicalization.py tests/test_fingerprints.py
uv run --offline skill-miner validate-session fixtures/sessions/01-success-a.json
python3.10 -m compileall -q src tests
git diff --check
```

The latest Milestone 4 validation passed Ruff and `git diff --check`; its
focused artifact test command reported `6 passed`. The complete local suite
and Python 3.10 compilation also passed (`106 passed`).

## Judge Quick Start

```bash
git clone https://github.com/obscrivn/codex-skill-miner.git
cd codex-skill-miner
uv sync --frozen --dev
uv run skill-miner demo
```

The demo runs entirely offline from the bundled canonical sessions and Git
bundle. It writes `artifacts/demo/evaluation.json` plus one qualified workflow
under `artifacts/demo/workflows/<fingerprint>/`.

## Running the Project

Validate one record from the included canonical dataset:

```bash
uv sync --frozen --dev
uv run skill-miner validate-session fixtures/sessions/01-success-a.json
```

The command prints a concise validation summary by default. Add `--json` to
print the full validated canonical JSON. `NormalizedJsonAdapter` also loads
the six `fixtures/sessions/*.json` files in lexical filename order for
deterministic ingestion. Mine the fixture dataset directly from its portable
Git bundle:

```bash
uv run skill-miner mine \
  --sessions fixtures/sessions \
  --repo fixtures/demo-repo.bundle \
  --output artifacts/mining
```

Or use an already-restored repository directory:

```bash
git clone --quiet fixtures/demo-repo.bundle artifacts/demo-repo
uv run skill-miner mine \
  --sessions fixtures/sessions \
  --repo artifacts/demo-repo \
  --output artifacts/mining
```

Write deterministic artifacts from the resulting authoritative evaluation:

```bash
uv run skill-miner write-workflows \
  --evaluation artifacts/mining/evaluation.json \
  --output artifacts/workflows
```

Each qualified group writes `workflow.json` and `workflow.md` under a
fingerprint-digest directory. Unqualified groups produce no workflow artifact.
The Markdown records direct evidence and states that promotion and `SKILL.md`
generation are not yet performed.

## Next Milestone

No additional implementation phase is active. Ranking, similarity, reports,
skill generation, promotion, and enrichment remain deferred.

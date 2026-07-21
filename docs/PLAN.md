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

Discovery and qualification depend only on exact workflow recurrence, provisional success rate, boolean evidence completeness, and the thresholds in this document. Ranking is deferred beyond Milestone 3.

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
Restored Git bundle ─────┘
                                  ↓
                     Canonical activity sequence
                                  ↓
                   Collapse consecutive duplicates
                                  ↓
                       Exact workflow fingerprint
                                  ↓
             Recurrence + provisional success + completeness
                                  ↓
             Deterministic qualified-workflow artifacts
```

Use Python 3.10, `uv`, Pydantic, Typer, pytest, and Ruff. Do not add a database, server, frontend framework, vector store, embedding model, or required OpenAI dependency.

## Current implementation boundary

Pydantic is a runtime dependency. The repository implements frozen, versioned canonical contracts, deterministic SHA-256 workflow fingerprinting, exact grouping, fixed-gate evaluation and qualification, byte-stable `evaluation.json`, and deterministic qualified-workflow JSON and Markdown artifacts. It does not implement ranking, report generation, skill generation, or enrichment.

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
2. At least one `targeted-test` has status `passed` and exit code `0`.
3. At least one `full-test` has status `passed` and exit code `0`.
4. No test failure occurs after the final passing full-test.
5. The canonical sequence ends with `commit`.

This indicates test-backed committed work, not proven production correctness or developer productivity.

### Evidence completeness

Completeness is boolean per session; no partial evidence weights are permitted. A session is complete only when its non-null `commit_sha` resolves exactly, every workflow event has `source_event_id`, and every targeted/full-test event has a command, validation status, and exit code. Repository languages, manifests, branch, revision metadata, remote URL, and changed-file lists do not affect completeness. Group completeness is complete sessions divided by all sessions with the exact fingerprint.

## Discovery, qualification, and promotion

Sessions with identical fingerprints form one candidate group. No fuzzy clustering is used for candidate formation.

A group qualifies only when:

- At least three provisionally successful supporting sessions share the exact fingerprint.
- Provisional success rate is at least 75% across all sessions with that fingerprint.
- Evidence completeness is at least 90%.

Sort provisionally successful sessions by stable `session_id` and select the first session for each distinct resolved commit SHA as supporting evidence. Successful recurrence is the number of selected supporting sessions. Duplicate-commit sessions remain in the success-rate numerator and denominator but cannot inflate recurrence. Report supporting commits as evidence; do not add a separate numeric distinct-commit gate.

Milestone 3 does not rank qualified groups. Serialize groups lexicographically by fingerprint only to make output deterministic.

A candidate is promotion-eligible only when it has at least three provisionally successful sessions, a 100% provisional success rate, 100% evidence completeness, a passing `skill-miner validate-skill` result, and explicit human approval. Promotion never automatically writes to a personal Codex skill directory.

Similarity has no Milestone 3 or Milestone 4 semantics. A non-identical workflow is simply a different fingerprint group. Similarity language, scoring, and display remain deferred and must never affect exact grouping or qualification.

## Demo data and artifacts

The `fixtures/sessions/` directory is one strict demonstration dataset. Each fixture file contains exactly one canonical `SessionRecord`; any non-JSON entry or duplicate `session_id` is rejected. The six `*.json` files are loaded in lexical filename order only to guarantee deterministic ingestion and output, never as analytical evidence. The dataset contains three complete, provisionally successful sessions with the exact fingerprint `inspect → search → edit → targeted-test → full-test → commit`; one failed session with a different fingerprint; one complete, provisionally successful singleton with a different fingerprint; and one incomplete session. Supporting sessions reference distinct resolved commits as evidence of independent successful executions. Duplicate-commit and exact 75%/90% boundary cases use in-memory unit-test records.

Store prepared Git evidence in `fixtures/demo-repo.bundle` and restore it with standard Git: `git clone --quiet fixtures/demo-repo.bundle artifacts/demo-repo`. Do not implement repository generation, a custom restore command, changed-file collection, or repository metadata collection.

The later report must visibly show that three independent sessions produced the same fingerprint, each explicitly links to distinct commit evidence, each recorded passing targeted and full tests, and the group passed every qualification threshold.

“Passing commit” means a commit explicitly linked to a session with recorded passing test evidence; Git alone does not prove a commit passes.

```text
artifacts/workflows/
└── <sha256-digest>/
    ├── workflow.json
    └── workflow.md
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

### 2. Normalized ingestion (revised)

#### Phase 1 (completed)

✓ Canonical workflow contracts

#### Phase 2 (completed)

- Normalized JSON fixture
- `NormalizedJsonAdapter`
- Session-loading CLI
- Validation

```bash
uv run skill-miner validate-session fixtures/sessions/01-success-a.json
uv run pytest -q tests/test_normalized_adapter.py
```

### 3. Deterministic exact-workflow qualification

Demonstrate that repeated, test-backed engineering workflows can be deterministically discovered and qualified from canonical workflow sessions with explicit Git evidence:

```text
Git bundle
→ exact SHA resolution
→ session completeness
→ deterministic SHA-256 workflow fingerprint
→ exact fingerprint grouping
→ qualification
→ evaluation.json
```

Milestone 3 excludes similarity, ranking, promotion, reporting, skill generation, and AI enrichment. It does not change the canonical contracts or root package exports.

#### Approved simplifications

- Use a checked-in Git bundle rather than a bare repository or repository generator. A bundle is a single portable Git transport file that survives normal GitHub clone and archive workflows.
- Restore the bundle with standard Git; do not add restore application code.
- Resolve explicit full SHAs only. Do not collect changed files or descriptive repository metadata.
- Treat completeness as boolean per session with no partial weights.
- Integrate distinct commit evidence into successful recurrence instead of adding an independent commit-count gate.
- Do not rank qualified groups. Lexicographic fingerprint ordering exists only for byte-stable serialization.
- Give non-identical workflows no additional semantics; similarity remains deferred.
- Use six canonical demonstration session records, each stored as a separate fixture file in one lexically loaded dataset. Keep duplicate-commit and threshold-boundary cases in memory for tests.
- Do not emit derived percentages, scores, timestamps, presentation text, or promotion state.

#### Phase 3A — Git bundle and focused fixtures

- Add `fixtures/demo-repo.bundle` and six canonical demonstration session fixture files.
- Load the `fixtures/sessions/` dataset by lexical filename order only for deterministic ingestion and output, validating one `SessionRecord` per file; filenames must not affect analysis.
- Restore the bundle with `git clone --quiet fixtures/demo-repo.bundle artifacts/demo-repo`.
- Implement exact SHA resolution with argument-safe local Git subprocess calls.
- Test valid, unknown, null, abbreviated, and duplicate commit evidence.
- Confirm that timestamps, paths, branches, and messages cannot create linkage.

Phase 3A validation restores the prepared bundle through the focused Git-evidence
tests, which use the standard `git clone` command above.

```bash
uv run --offline pytest -q tests/test_normalized_adapter.py tests/test_git_evidence.py
uv run --offline skill-miner validate-session fixtures/sessions/01-success-a.json
uv run --offline ruff check .
git diff --check
```

#### Phase 3B — Canonicalization and deterministic fingerprinting

- Read activities in contract-validated event sequence order.
- Collapse only adjacent duplicate activities; preserve non-adjacent repetition.
- Serialize the collapsed sequence with `|` and hash its UTF-8 bytes with SHA-256.
- Use `algorithm: activity-sequence-v1` and `fingerprint_id: sha256:<digest>`.
- Test that timestamps, paths, summaries, task text, validation outcomes, repository metadata, and presentation content cannot affect fingerprints.

Phase 3B implements only canonicalization and deterministic fingerprinting.
Provisional success and boolean completeness remain deferred evaluator work.

The locked fingerprint example is:

```text
inspect
→ search
→ edit
→ targeted-test
→ full-test
→ commit

inspect|search|edit|targeted-test|full-test|commit

SHA-256:
2966bde82b87a0654f0d187ad3c9df275ce679f338b1cbea0bcba635f271b649
```

A known-digest test must compute that digest from the exact literal canonical string and fail if serialization or hashing changes.

```bash
uv run --offline pytest -q tests/test_canonicalization.py tests/test_fingerprints.py
uv run --offline ruff check .
git diff --check
```

#### Phase 3C — Exact grouping and qualification

- Group only by `fingerprint_id`.
- Evaluate each session independently.
- Sort provisionally successful sessions by `session_id` and select the first session for each distinct resolved commit SHA as supporting evidence.
- Count selected supporting sessions as successful recurrence. Duplicate-commit sessions remain in success-rate calculations but do not add recurrence.
- Calculate success and completeness as numerator/denominator pairs using integer comparisons.
- Qualify a group only when successful recurrence is at least `3`, provisional success is at least `75%`, and completeness is at least `90%`.
- Add `skill-miner mine` and write byte-stable `evaluation.json`.
- Emit groups in lexicographic fingerprint order without assigning ranks.

Phase 3C is implemented with fixed integer threshold comparisons and no configurable policy inputs.

Qualification rationale is restricted to:

```text
qualified
insufficient-recurrence
insufficient-success
insufficient-completeness
insufficient-git-evidence
```

A qualified group emits only `qualified`. An unqualified group emits every applicable code in this fixed order: `insufficient-git-evidence`, `insufficient-recurrence`, `insufficient-success`, `insufficient-completeness`. Use `insufficient-git-evidence` only when null, unresolved, or duplicate commit evidence prevents sufficient independent supporting recurrence or causes success/completeness to fail.

`evaluation.json` contains only `schema_version` and exact groups. Each group contains its fingerprint ID, canonical representation, per-session ID/commit/resolution/success/completeness evidence, selected supporting session/commit pairs, successful recurrence, success numerator/denominator, completeness numerator/denominator, qualified boolean, and rationale codes. It must not contain percentages, ranks, scores, similarity, generated timestamps, task descriptions, changed files, repository metadata, presentation text, promotion state, or AI explanations.

```bash
git clone --quiet fixtures/demo-repo.bundle artifacts/demo-repo

uv run --offline pytest -q \
  tests/test_git_evidence.py \
  tests/test_canonicalization.py \
  tests/test_fingerprints.py \
  tests/test_session_evaluation.py \
  tests/test_qualification.py \
  tests/test_mining_cli.py

uv run --offline skill-miner mine \
  --sessions fixtures/sessions \
  --repo artifacts/demo-repo \
  --output artifacts/mining

uv run --offline ruff check .
git diff --check
```

Milestone 3 passes only when the documented canonical string produces the locked digest, three successful sessions form one exact group with three distinct resolved supporting commits, the failed and singleton sessions form different fingerprint groups, the incomplete session remains unqualified, exactly one group qualifies, in-memory tests prove the 75% and 90% boundaries, duplicate commits cannot inflate recurrence, repeated runs produce byte-identical `evaluation.json`, and no similarity, ranking, report, promotion, skill-generation, network, or AI dependency exists.

### 4. Deterministic qualified-workflow artifacts (completed)

Read `evaluation.json` as the authoritative evidence source and write one
artifact directory for each already-qualified exact-fingerprint group. The
stable directory name is the digest from `fingerprint_id`; it is not an
AI-generated workflow name.

Each directory contains byte-stable `workflow.json` and `workflow.md`. Both
artifacts include only canonical activity steps derived from
`canonical_representation`, qualification metrics, selected supporting session
IDs and commit SHAs, the fingerprint, and qualification rationale. Markdown
states that promotion and `SKILL.md` generation are not yet performed.

Milestone 4 does not recalculate or reinterpret qualification and does not add
AI-written text, ranking, similarity, promotion, reports, HTML, `SKILL.md`,
network access, or OpenAI dependencies.

```bash
uv run --offline skill-miner mine \
  --sessions fixtures/sessions \
  --repo fixtures/demo-repo.bundle \
  --output artifacts/milestone-4/mining
uv run --offline skill-miner write-workflows \
  --evaluation artifacts/milestone-4/mining/evaluation.json \
  --output artifacts/milestone-4/workflows
uv run --offline pytest -q tests/test_workflow_artifacts.py
uv run --offline ruff check .
git diff --check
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
uv run --offline skill-miner mine --sessions fixtures/sessions --repo fixtures/demo-repo.bundle --output artifacts/demo/mining
uv run --offline skill-miner write-workflows --evaluation artifacts/demo/mining/evaluation.json --output artifacts/demo/workflows
```

After dependency installation, the demo must complete in under two minutes, make no network calls, require no API key, produce exactly one qualified workflow artifact, and write `artifacts/demo/workflows/<sha256-digest>/workflow.md`.

## Reusable skills, risks, and deferred scope

Use `AGENTS.md` for repository conventions. Do not create a development skill before a workflow repeats. Generate candidates under `artifacts/`, forward-test them after Milestone 5, and promote only with explicit approval.

Main risks: synthetic fixtures can overstate quality; provisional success is a proxy; exact fingerprints reduce recall; explicit SHA requirements reduce attribution coverage; and generated skills can overfit. The MVP accepts reduced recall for determinism and auditability.

Assume one repository per session, ordered events, full SHA or null, local Git, Python 3.10+, sanitized inputs, and test commands treated only as data.

Explicitly defer native Codex transcript ingestion, OpenAI enrichment, arbitrary transcript import, fuzzy commit attribution, fuzzy qualification clustering, hosted services, databases, automatic skill installation, production telemetry, causal productivity research, and license selection.

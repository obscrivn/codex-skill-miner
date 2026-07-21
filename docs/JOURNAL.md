# Codex Skill Miner – Hackathon Journal

This is the canonical engineering journal for Codex Skill Miner. It records
the project’s milestone-based human–Codex collaboration, decisions, validation
evidence, reviews, and lessons learned.

## Final MVP Outcome

The completed MVP demonstrates deterministic workflow mining from AI-assisted
engineering sessions.

The bundled demonstration:

- analyzes 6 canonical sessions
- discovers 4 exact workflow fingerprints
- qualifies 1 engineering workflow
- validates it using 3 independent Git commits
- produces deterministic JSON, Markdown, and HTML workflow artifacts

This implementation remains completely offline and uses no runtime LLM.

## Potential Value

By discovering recurring engineering workflows and representing them as
deterministic artifacts, future systems may reduce repeated prompting,
encourage reusable engineering practices, and improve workflow consistency.

These outcomes are design goals rather than results demonstrated by the MVP.

## Human–AI Collaboration

### Codex

Codex accelerated implementation by generating code, proposing architecture,
writing tests, debugging, and running the repository's milestone-validation
process.

### GPT-5.6

GPT-5.6 was used primarily for research and engineering review. It helped
refine the project architecture, README, workflow presentation,
documentation, and engineering rationale.

### Human Responsibilities

The human author:

- defined the research hypothesis
- approved architecture
- established qualification policies
- reviewed all implementations
- accepted or rejected engineering proposals
- approved every commit
- determined project scope and future direction

Neither Codex nor GPT-5.6 is a runtime dependency.

## Lessons Learned

Several themes emerged throughout development.

Deterministic engineering boundaries simplified implementation and review.

Separating evidence from presentation allowed the user experience to improve
without affecting qualification.

Iterative review by Codex and GPT-5.6 frequently identified usability and
documentation improvements after functional implementation was complete.

Perhaps the most important lesson was that evidence should determine workflow
qualification, while AI should assist only in explanation and future enrichment.

## Outcomes

Several architectural principles guided every milestone.

- Offline-first execution
- Evidence before AI
- Canonical immutable contracts
- Explicit Git linkage only
- Exact fingerprint grouping
- Deterministic qualification
- Human approval before workflow promotion

These principles intentionally separate workflow evidence from future AI
presentation or enrichment.

## Milestone Journal

### Planning

**Objective**: Define the research hypothesis, establish the system
architecture, and create an implementation roadmap before writing application
code.

**Collaboration**: Codex collaborated throughout the planning process by:

- evaluating multiple architecture alternatives,
- defining a five-milestone implementation roadmap,
- specifying validation criteria for every milestone,
- generating the initial engineering plan,
- creating reusable engineering skills for milestone validation and commit preparation.

Codex also proposed simplifying several high-risk design decisions by:

- replacing inferred Git/session correlation with explicit commit references,
- using deterministic workflow fingerprints instead of fuzzy workflow inference,
- treating sequence similarity as supporting evidence rather than qualification,
- postponing native Codex transcript ingestion to a future adapter,
- postponing OpenAI enrichment until after the deterministic workflow was complete.

**Engineering decisions**: After reviewing the proposed alternatives, the
simplified architecture was adopted because it:

- reduced implementation risk,
- improved determinism,
- increased reproducibility,
- established clear architectural boundaries,
- kept the MVP achievable within the hackathon timeframe.

**Lesson learned**: Planning with Codex before implementation reduced
architectural uncertainty, eliminated unnecessary complexity, and produced
reusable engineering artifacts that guided every subsequent milestone.

The planning phase also demonstrated that Codex provided its greatest value during architecture exploration, scope reduction, risk analysis, and implementation planning, rather than solely through code generation.

Planning established a clear separation of responsibilities: the human owned
the research direction, product vision, and architectural decisions, while
Codex translated those decisions into implementation plans, engineering
artifacts, and validation workflows.

### Milestone 1

**Objective**: Focus on engineering infrastructure rather than application
features.

**Collaboration**: Codex helped translate the architecture into project
artifacts, repository structure, and development workflow. It validated the
milestone automatically, used a reusable commit-formatter skill to propose
commit messages, and preserved the approved constraints.

**Engineering decisions**:

- Chose Python 3.10 compatibility, `uv`, a source-layout package, and
  repository-local validation and commit-preparation skills.
- Kept dependencies and the public interface minimal to reduce accidental API
  surface.
- Used a frozen, typed architecture contract so offline-first and
  deferred-enrichment boundaries were testable.
- Deferred session records, Git evidence, workflow mining, reporting, and
  enrichment to later milestones.

**Lesson learned**: A small executable architecture contract is more durable
than documentation alone: the CLI and tests make boundaries visible and
checkable. An explicit milestone contract also helped Codex defer later
features and distinguish environment failures from product failures.

**Risks addressed**: The project gained a reproducible locked environment, a
verified CLI entry point, documented and tested no-OpenAI-runtime-dependency
boundaries, Python 3.10 compilation coverage, and replayable milestone
validation commands.

**Remaining risks**: A clean dependency installation still needs package
access; the offline-first guarantee applies to the runtime core. Python 3.10
was checked by compilation rather than a full test run, and dependency checks
are not a complete runtime network sandbox.

**Carry forward**: Preserve the offline-first, evidence-before-AI contract;
keep interfaces typed and small; retain deterministic, reviewable inputs and
evidence; and rerun the approved validation process after milestone changes.

Rather than immediately implementing workflow mining, Milestone 1 established
a deterministic engineering foundation. Codex translated the approved
architecture into executable project infrastructure while respecting strict
architectural boundaries and milestone scope.

### Milestone 2 Phase 1

**Objective**: Establish canonical workflow data contracts that define the
project's public API before implementing workflow ingestion, mining, or skill
discovery.

**Collaboration**: Codex translated the approved architecture into executable canonical contracts using Pydantic models and generated serialization tests, package exports, and contract validation. It then performed a structured architectural review of its own implementation, identifying several integrity risks including evidence versus presentation boundaries, Git linkage semantics, missingness semantics, extension governance, and model immutability.

**Engineering decisions**:
- Intentionally narrowed the original Milestone 2 to focus exclusively on the canonical workflow contracts before implementing ingestion or processing logic
- Treated the canonical workflow contracts as the project's primary public API
- Separated evidence-backed CandidateSkill data from optional presentation content to ensure AI-generated descriptions cannot influence qualification
- Adopted explicit semantics where None represents unknown or not collected data, while an empty collection represents observed but empty data.


**Lesson learned**: Reducing Milestone 2 to the contract layer proved to be
the right engineering decision. Freezing the canonical schema before
implementing adapters or workflow mining exposed architectural issues while
they were still inexpensive to resolve.
This phase demonstrated that Codex can effectively perform structured
engineering reviews, with human oversight remaining essential for approving
architectural and research-driven decisions.

**Result**: Established a stable canonical public API before downstream implementation.

### Milestone 2 Phase 2

**Objective**: Implement the first deterministic workflow-ingestion pipeline
by loading a normalized workflow session into the canonical contracts without
introducing workflow mining, scoring, or AI inference.

**Collaboration**: Codex translated the approved contracts into the first working ingestion pipeline by implementing the normalized JSON adapter, validation command, canonical fixture, adapter tests, and documentation.

Following implementation, Codex performed a structured integration review focused on adapter responsibilities, layering, error handling, CLI behavior, documentation, and test coverage. Based on the review, it identified a few issues.

**Engineering decisions**:
- Limited the adapter to deterministic loading and validation only.
- Introduced concise human-readable CLI output while providing an explicit `--json` option for machine-readable output.
- Normalized adapter failures into deterministic user-facing CLI errors.
- Expanded negative test coverage without increasing architectural complexity.

**Lesson learned**: A second review cycle demonstrated that once the canonical contracts were stabilized, subsequent revisions focused primarily on usability, robustness, and developer experience rather than architectural redesign.

**Result**: Established the first executable deterministic ingestion pipeline.
A normalized JSON workflow session can be validated, loaded into the canonical
data model, and verified through a CLI before downstream processing.

### Milestone 3 Phase 3A
**Objective**: Establish a deterministic evidence layer by introducing
canonical workflow session fixtures and explicit Git evidence without
implementing workflow fingerprinting or qualification.

**Collaboration**: Codex implemented the portable Git evidence bundle,
canonical session fixtures, deterministic dataset loading, and validation tests
while preserving the approved architectural boundaries. A structured
implementation review identified improvements to dataset integrity and
reproducibility. Following human review, the implementation was refined to
reject malformed datasets, enforce unique session identifiers, and strengthen
deterministic loading behavior.

**Engineering decisions**:
- Adopted one canonical SessionRecord per JSON file.
- Treated fixtures/sessions as one deterministic dataset loaded in lexical order.
- Required explicit full Git commit references only.
- Rejected inferred Git linkage.
- Made dataset validation strict by rejecting non-JSON files and duplicate session identifiers.
- Deferred fingerprinting, grouping, qualification, ranking, and AI enrichment.

**Lesson learned**: Separating evidence acquisition from workflow analysis simplified both implementation and testing. Treating the session directory as a strict dataset improved reproducibility and prevented ambiguous input from silently influencing later workflow mining.

**Result**: Established a reproducible evidence foundation consisting of a canonical demonstration dataset, strict dataset validation, and explicit Git commit resolution.

### Milestone 3 Phase 3B
**Objective**: Implement deterministic workflow fingerprint generation from validated workflow sessions while preserving explainability and algorithmic reproducibility.

**Collaboration**: Codex implemented canonical activity extraction, adjacent duplicate collapse, canonical serialization, SHA-256 fingerprint generation, and comprehensive algorithm tests.

A structured algorithm review confirmed that the implementation remained deterministic, explainable, and independent of timestamps, repository metadata, validation outcomes, and AI-generated content. Following review, additional boundary tests were added before acceptance.

**Engineering decisions**:
- Used contract-authoritative event order.
- Collapsed adjacent duplicate activities only.
- Preserved non-adjacent repetitions.
- Adopted SHA-256 over a canonical UTF-8 activity sequence.

**Interesting Observation**: Reviewing each implementation phase before committing consistently uncovered boundary conditions and edge cases that were inexpensive to correct while the implementation scope remained small.
Our implementation workflow evolved into:
→ Goal revision
→ Human Approval
→ Implementation
→ Human Review
→ AI Revision with concerns and review criteria
→ Human Review
→ Targeted Revision
→ Commit

**Result**: Established the project's first deterministic workflow fingerprint
algorithm.

### Milestone 3 Phase 3C
**Objective**: Evaluate canonical workflow sessions, group identical deterministic fingerprints, and qualify repeated successful workflows

**Collaboration**: Codex implemented the deterministic evaluation and qualification pipeline from the approved Milestone 3 plan.

It also performed structured reviews that identified:

- incomplete rule-level test coverage,
- duplicate commit evidence incorrectly missing the `insufficient-git-evidence` rationale,
- same-fingerprint failure denominator cases,
- incomplete-session completeness cases,
- stale README language,

Human review determined a mismatch between the Git bundle fixture and the `mine --repo` CLI interface

**Engineering decisions**:
- Group sessions only by exact deterministic fingerprint.
- Treat success and completeness as separate qualification dimensions.
- Keep concise human CLI output separate from machine-readable JSON.
- Recognize that a portable Git bundle must either be restored explicitly or supported directly by the CLI.

**Bugs and Review Findings**:

The new review-revise loop caught several issues before commit:
- duplicate commit evidence could prevent recurrence but failed to emit `insufficient-git-evidence`,
- provisional-success rules lacked isolated tests,
- completeness rules lacked isolated tests,
- incomplete same-fingerprint sessions were not directly tested in the group denominator,
- deterministic output was initially tested only as parsed content rather than byte-for-byte,
- README documentation contradicted the implemented evaluation capability,
- the documented `mine` command accepted a bundle path while the implementation expected a Git directory.

These findings were resolved or identified for immediate CLI integration refinement before the milestone was finalized.

**Lessons learned**: The main risk in deterministic qualification was not the fingerprint algorithm itself, but accurately encoding and testing the human-approved policy rules. Broad integration tests were insufficient for validating research claims. Each success, completeness, and evidence rule required an isolated test so failures could be traced to one explicit policy boundary.
Testing the CLI manually as a user also uncovered an interface mismatch that unit tests did not reveal. This reinforced the value of combining automated validation with real end-to-end terminal testing.

**Result**: Completed the first end-to-end deterministic workflow mining pipeline.

### Milestone 4
**Objective**: Transform deterministic workflow qualification into developer-friendly artifacts that explain what was discovered, why it qualified, and how it could evolve into a reusable AI skill (next milestone).
**Collaboration**: GPT-5.6 and Codex were particularly valuable during this milestone for reviewing the project from the perspective of a first-time judge rather than an implementer.
Several improvements originated from this iterative review:
- simplifying the README structure,
- improving CLI onboarding,
- replacing report-style output with workflow analysis,
- introducing an HTML dashboard,
- emphasizing deterministic evidence before presentation.

**Engineering decisions**: The biggest architectural decision was separating evidence from presentation.

**Challenges**:
The first implementation technically worked but revealed an important usability problem. Although the generated workflow contained accurate evidence, it primarily presented raw activity labels. Reviewing the artifact from a judge's perspective by a human showed that it looked more like a parser output than a workflow discovery system. The project was correctly discovering reusable workflows, but it was not clearly communicating that discovery.


**Result**: Generated deterministic workflow.json and workflow.md artifacts directly from the authoritative evaluation.json.
Added deterministic workflow.html for browser-based viewing.

**Lesson learned**: One of the biggest lessons from this milestone was that deterministic engineering alone is not enough.
A technically correct artifact can still fail to communicate the project's contribution. Separating algorithm, evidence, and presentation made it possible to improve the developer experience dramatically without changing the underlying research or qualification logic.

### Next Steps (not implemented yet)
With workflow qualification and presentation complete, the next milestone shifts from discovering workflows to packaging them as reusable AI skills.
Planned work includes:
- deterministic SKILL.md generation,
- AI enrichment for naming and documentation,
- workflow similarity and clustering,
- skill validation,
- promotion workflows,
- integration into the broader Skills ecosystem.

# Codex Skill Miner

## Problem
AI coding assistants increasingly produce successful engineering workflows, but these workflows remain embedded in individual sessions. There is currently no systematic way to discover, validate, and promote repeated successful workflows into reusable engineering skills.
## Research Hypothesis
Can successful AI engineering workflows be automatically discovered,
validated, and promoted into reusable skills?
## Why this matters
Workflows are reusable engineering knowledge which can lead to fewer repeated prompts, fewer tokens, more deterministic workflows and better collaboration between AI and humans.
## Architecture Decisions
...

## Engineering Journal
### Planning
**Objective**: Define the research hypothesis, establish the system architecture, and create an implementation roadmap before writing any application code.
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

**Engineering decisions**: 
After reviewing the proposed alternatives, the simplified architecture was adopted because it:
- reduced implementation risk,
- improved determinism,
- increased reproducibility,
- established clear architectural boundaries,
- kept the MVP achievable within the hackathon timeframe.

**Lesson learned**: Planning with Codex before implementation reduced architectural uncertainty, eliminated unnecessary complexity, and produced reusable engineering artifacts that guided every subsequent milestone.

The planning phase also demonstrated that Codex provided its greatest value during architecture exploration, scope reduction, risk analysis, and implementation planning, rather than solely through code generation.

Planning established a clear separation of responsibilities: the human owned
the research direction, product vision, and architectural decisions, while
Codex translated those decisions into implementation plans, engineering
artifacts, and validation workflows.

### Milestone 1

**Objective**: Focusing on engineering infrastructure rather than application features. 

**Collaboration**: Codex helped translate the architecture into the project artifacts, repository structure, and development workflow. It validated the milestone automatically, used a reusable commit-formatter skill we created before Milestone 1 to propose commit messages. It explicitly preserved all the constraints.

**Engineering decisions**: 
- minimal dependencies and minimal public interface, which reduces any accidental API surfaces

**Lesson learned**: because the milestone contract is explicit, Codex deferred from implementing features from other milestones. The validator was able to understand when the issue is an environment failure and not a product failure.

Today we completed the planning phase and Milestone 1. Rather than immediately implementing workflow mining, we focused on establishing a deterministic engineering foundation. Codex acted as an implementation partner by translating the approved architecture into executable project infrastructure while respecting strict architectural boundaries and milestone scope.

### Milestone 2 Phase 1
**Objective**: Establishing the canonical workflow data contracts that define the project's public API before implementing workflow ingestion, mining, or skill discovery.

**Collaboration**: Codex translated the approved architecture into executable canonical contracts using Pydantic models and generated serialization tests, package exports, and contract validation. It then performed a structured architectural review of its own implementation, identifying several integrity risks including evidence versus presentation boundaries, Git linkage semantics, missingness semantics, extension governance, and model immutability.

**Engineering decisions**: 
- Intentionally narrowed the original Milestone 2 to focus exclusively on the canonical workflow contracts before implementing ingestion or processing logic

- Treated the canonical workflow contracts as the project's primary public API

- Separated evidence-backed CandidateSkill data from optional presentation content to ensure AI-generated descriptions cannot influence qualification

- Adopted explicit semantics where None represents unknown or not collected data, while an empty collection represents observed but empty data.


**Lesson learned**: Reducing Milestone 2 to the contract layer proved to be the right engineering decision. Freezing the canonical schema before implementing adapters or workflow mining exposed several architectural issues while they were still inexpensive to resolve.
Today we demonstrated that Codex can effectively perform structured engineering reviews, whith human oversight remaining essential for approving architectural and research-driven design decisions.

**Result**: Established a stable canonical public API before downstream implementation.

### Milestone 2 Phase 2
**Objective**: Implementing the first deterministic workflow ingestion pipeline by loading a normalized workflow session into the canonical contracts without introducing workflow mining, scoring, or AI inference.

**Collaboration**: Codex translated the approved contracts into the first working ingestion pipeline by implementing the normalized JSON adapter, validation command, canonical fixture, adapter tests, and documentation.

Following implementation, Codex performed a structured integration review focused on adapter responsibilities, layering, error handling, CLI behavior, documentation, and test coverage. Based on the review, it identified a few issues.

**Engineering decisions**: 
- Limited the adapter to deterministic loading and validation only.
- Introduced concise human-readable CLI output while providing an explicit `--json` option for machine-readable output.
- Normalized adapter failures into deterministic user-facing CLI errors.
- Expanded negative test coverage without increasing architectural complexity.

**Lesson learned**: A second review cycle demonstrated that once the canonical contracts were stabilized, subsequent revisions focused primarily on usability, robustness, and developer experience rather than architectural redesign.

**Result**: Established the first executable end-to-end deterministic workflow: ingestion pipeline. A normalized JSON workflow session can now be validated, loaded into the canonical data model, and verified through a CLI interface before any downstream processing.

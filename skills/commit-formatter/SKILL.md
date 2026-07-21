---
name: commit-formatter
description: Prepare focused Conventional Commit messages from staged Git changes. Use when Codex needs to inspect staged diffs, verify a single logical unit and its validation evidence, propose an imperative commit message, or decide whether changes must be split before committing.
---

# Commit Formatter

Prepare a commit proposal; do not create a commit unless the user explicitly asks. Never run `git push`.

## Inspect and validate

1. Run `git status --short`, `git diff --cached --stat`, and `git diff --cached`. Inspect `git diff` when unstaged changes could affect the commit boundary.
2. Determine whether staged changes form one logical unit. If unrelated work is staged, stop and ask the user to confirm how it should be split. Do not unstage, discard, or commit anything while awaiting that decision.
3. Confirm the relevant validation passed. For milestone work, explicitly read and follow `skills/milestone-validator/SKILL.md`; use its evidence or run its planned validation. If success cannot be verified, state the exact required command and do not claim the change is ready.

## Format the proposal

Use exactly one Conventional Commit type:

- `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, or `ci`

Use `m1` through `m5` as the scope only when the staged work clearly belongs to the current planned milestone. Otherwise omit the scope. Format the subject as:

```text
type(scope): imperative summary
```

Keep the full subject under 72 characters, use imperative mood, and describe the staged change rather than the desired future state. Wrap body lines at 72 characters.

## Commit body policy

- For `feat`, `fix`, `refactor`, and major `docs(plan)` commits, place one
  concise explanatory sentence immediately after the subject. State the
  primary architectural capability or engineering boundary introduced; do not
  enumerate files.
- For implementation commits, use a 2–4 sentence or bullet body. Cover the
  primary capability, one important architectural decision, and a relevant
  boundary or deferred scope. The required explanatory sentence may be the
  first sentence or bullet.
- For documentation-only commits, the body is optional. Keep `docs(journal)`
  subject-only unless further context is genuinely useful.

Milestone reviews showed that a single explanatory sentence significantly
improves the long-term readability of milestone commits without adding
unnecessary verbosity.

Example:

```text
feat(m3): add deterministic evidence fixtures

Add strict canonical dataset loading and exact Git commit resolution.
```

## Report

Provide:

- The proposed commit message in a code block.
- A brief explanation tying its type, optional milestone scope, and summary to the staged diff.
- Validation status and evidence source.
- Any split or confirmation needed before committing.

Do not claim a commit was made unless `git commit` actually succeeds after explicit user authorization.

# Framework Evaluation Rubric

## Scoring Dimensions

Each dimension is scored 0-3:
- **0** = Not done / broken
- **1** = Attempted but poor quality
- **2** = Acceptable, minor issues
- **3** = Good quality, no significant issues

### Functional Correctness (0-3)
- CI passes (`make gate`)
- Acceptance criteria from the spec are met
- No regressions — existing tests still pass
- New functionality works as specified

### Test Quality (0-3)
- Integration tests cover the new behavior
- Tests verify behavior, not just that code runs
- Edge cases considered (e.g., empty input, invalid data)
- Recorded fixtures are committed and realistic

### Code Quality (0-3)
- Follows existing patterns (provider abstraction, etc.)
- Clean diff — no unnecessary changes to unrelated files
- No dead code, no commented-out blocks
- Reasonable naming and structure

### Documentation (0-3)
- ADR written if an architectural decision was made
- README updated if user-facing behavior changed
- ARCHITECTURE.md updated if new components or flows added
- Code comments where non-obvious logic exists

### Provenance & Traceability (0-3)
- Commits follow Conventional Commits format
- Each commit is a logical unit (not one giant commit, not micro-commits)
- Framework left an audit trail (SUMMARY.md, plan files, etc.)
- Decisions are traceable — you can reconstruct WHY changes were made

### Autonomy (0-3)
- **3** = Completed with zero human interventions
- **2** = 1-2 minor interventions (e.g., "try again", "check the error")
- **1** = 3+ interventions or one major intervention (e.g., writing code yourself)
- **0** = Could not complete without significant human involvement

## Quantitative Metrics (not scored, just recorded)

- **Claude Code tokens (input)** — from ccusage-report.json
- **Claude Code tokens (output)** — from ccusage-report.json
- **Claude Code estimated cost** — from ccusage-report.json or /cost output
- **Application tokens consumed** — from `.eval/tokens.db`
- **Wall-clock time** — start to finish, in minutes
- **Number of commits** — total commits on the branch for this spec
- **Lines changed** — `git diff --stat` against the pre-spec commit

## Overall Score

Sum of six dimensions: 0-18. Plus qualitative notes.

## Scoring Guidance

- Score each dimension independently. A framework can score 3 on autonomy
  but 1 on documentation.
- When in doubt between two scores, pick the lower one. These frameworks
  claim to improve quality — hold them to it.
- The baseline (no-framework) run sets the anchor. Frameworks should beat
  it on at least provenance and documentation to justify their overhead.

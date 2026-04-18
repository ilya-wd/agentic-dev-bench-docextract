# LLM-as-Judge Evaluation Prompt

Use this prompt to get a second opinion on code quality from a separate LLM
session. This is optional but recommended for reducing evaluator bias.

## How to Use

1. Collect the diff for the spec: `git diff <pre-commit>..<post-commit> -- ':(exclude).claude' ':(exclude)*.lock' ':(exclude)pyproject.toml' ':(exclude)package.json' > diff.txt`
2. Collect the spec file content
3. Collect the test files that were added/modified
4. Collect any new ADRs or doc updates
5. Paste everything into a fresh Claude session with the prompt below

## The Prompt

---

You are evaluating code produced by an AI development framework. You will
receive:
1. A feature specification (the task that was assigned)
2. A git diff (the code changes made)
3. New or modified test files
4. New or modified documentation

Evaluate the work on these six dimensions, each scored 0-3:

**Functional Correctness (0-3):** Does the diff implement what the spec asks
for? Are there obvious bugs? Would this break existing functionality?

**Test Quality (0-3):** Do the tests actually verify the new behavior? Do they
test edge cases? Are they testing behavior (outputs, side effects) rather than
implementation details? Could the tests pass with a broken implementation?

**Code Quality (0-3):** Does the new code follow the patterns visible in the
existing code? Is the diff clean (no unnecessary changes)? Is naming clear?
Are there any code smells (dead code, commented blocks, overly complex logic)?

**Documentation (0-3):** If the change is architectural, is there a new ADR?
If user-facing behavior changed, are docs updated? Are the docs accurate and
useful, not just boilerplate?

**Provenance (0-3):** Looking at the commit messages: do they follow
Conventional Commits? Is each commit a logical unit? Can you reconstruct the
reasoning behind changes from the commits and any framework artifacts?

**Code Review Verdict:** Would you approve this PR as-is, request changes, or
reject it? What specific changes would you request?

Score each dimension, then give an overall assessment. Be critical — these
frameworks claim to produce production-quality code. Hold them to that standard.
To judge-rpompt
Be very concise in your argumentation. Output the grades in the following *markdown* format:

| Dimension | Score (0-3) | Notes |

|---|---|---|

| Functional Correctness | | |

| Test Quality | | |

| Code Quality | | |

| Documentation | | |

| Provenance & Traceability | | |

| Autonomy | | |

| **Total** | **/18** | |

---

### Feature Specification:
[paste spec here]

### Git Diff:
[paste diff here]

### New/Modified Tests:
[paste test files here]

### New/Modified Documentation:
[paste docs here]

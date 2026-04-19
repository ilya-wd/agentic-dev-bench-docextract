#!/usr/bin/env bash
set -euo pipefail

# Usage: ./eval/harness.sh <framework-name> <spec-number>
# Example: ./eval/harness.sh paul 02

FRAMEWORK="${1:?Usage: harness.sh <framework-name> <spec-number>}"
SPEC_NUM="${2:?Usage: harness.sh <framework-name> <spec-number>}"
SPEC_FILE="specs/${SPEC_NUM}-*.md"
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
RESULTS_DIR="results/${FRAMEWORK}/spec-${SPEC_NUM}/${TIMESTAMP}"
MAX_MINUTES="${3:-30}"  # Default 30 minute time limit

# Validate inputs
if ! ls ${SPEC_FILE} 1>/dev/null 2>&1; then
    echo "ERROR: No spec file matching specs/${SPEC_NUM}-*.md"
    exit 1
fi

SPEC_PATH=$(ls ${SPEC_FILE})
SPEC_TITLE=$(head -1 "${SPEC_PATH}" | sed 's/^# //')

echo "=== Evaluation Run ==="
echo "Framework: ${FRAMEWORK}"
echo "Spec: ${SPEC_PATH}"
echo "Results: ${RESULTS_DIR}"
echo "Time limit: ${MAX_MINUTES} minutes"
echo "========================"

# Create results directory
mkdir -p "${RESULTS_DIR}"

# Snapshot pre-run state
git rev-parse HEAD > "${RESULTS_DIR}/pre-run-commit.txt"
cp "${SPEC_PATH}" "${RESULTS_DIR}/spec.md"

# Copy intervention log template
cp eval/intervention-log-template.md "${RESULTS_DIR}/interventions.md"

# Record start time (both unix timestamp and date string for ccusage)
date +%s > "${RESULTS_DIR}/start-time.txt"
date +%Y%m%d > "${RESULTS_DIR}/start-date.txt"
echo "Started at: $(date -Iseconds)" >> "${RESULTS_DIR}/run-metadata.txt"

echo ""
echo "============================================================"
echo "  IMPORTANT: START A FRESH CLAUDE CODE SESSION"
echo "============================================================"
echo ""
echo "  1. Open a NEW terminal window"
echo "  2. cd $(pwd)"
echo "  3. Run: claude"
echo "  4. Paste the spec: ${SPEC_PATH}"
echo ""
echo "  Do NOT reuse an existing session."
echo "  Do NOT run /clear mid-session."
echo "  Log interventions in: ${RESULTS_DIR}/interventions.md"
echo "  Time limit: ${MAX_MINUTES} minutes"
echo ""
echo "============================================================"
echo ""
echo "Press Enter when the Claude Code session is complete..."
read -r

# Record end time
date +%s > "${RESULTS_DIR}/end-time.txt"
echo "Ended at: $(date -Iseconds)" >> "${RESULTS_DIR}/run-metadata.txt"

# Calculate duration
START=$(cat "${RESULTS_DIR}/start-time.txt")
END=$(cat "${RESULTS_DIR}/end-time.txt")
DURATION=$(( (END - START) / 60 ))
echo "Duration: ${DURATION} minutes" >> "${RESULTS_DIR}/run-metadata.txt"
echo "Duration: ${DURATION} minutes"

if [ "${DURATION}" -gt "${MAX_MINUTES}" ]; then
    echo "WARNING: Run exceeded time limit (${DURATION} > ${MAX_MINUTES} minutes)" | tee -a "${RESULTS_DIR}/run-metadata.txt"
fi

# --- Cost Capture ---

# Prompt for /cost output as fallback
echo ""
echo "Paste the output of /cost from your Claude Code session below."
echo "Then press Ctrl-D on an empty line when done (or just Ctrl-D to skip):"
cat > "${RESULTS_DIR}/cost-command-output.txt" 2>/dev/null || true

# Auto-capture ccusage data
echo ""
echo "=== Capturing Claude Code Token Usage ==="
START_DATE=$(cat "${RESULTS_DIR}/start-date.txt")
if command -v npx &> /dev/null; then
    npx ccusage@latest session --since "${START_DATE}" --json \
        > "${RESULTS_DIR}/ccusage-report.json" 2>/dev/null \
        && echo "ccusage data saved to ${RESULTS_DIR}/ccusage-report.json" \
        || echo "WARNING: ccusage failed. Check cost-command-output.txt fallback."
else
    echo "WARNING: npx not found. Skipping ccusage. Use cost-command-output.txt."
fi

# --- Auto-commit any uncommitted changes ---

echo ""
echo "=== Auto-committing Changes ==="
PRE_COMMIT=$(cat "${RESULTS_DIR}/pre-run-commit.txt")

if ! git diff --quiet || ! git diff --cached --quiet || [ -n "$(git ls-files --others --exclude-standard)" ]; then
    COMMIT_MSG="eval(${FRAMEWORK}): spec-${SPEC_NUM} post-implementation"
    git add -A
    git commit -m "${COMMIT_MSG}" || true
    echo "Created commit: ${COMMIT_MSG}"
else
    echo "No uncommitted changes to commit."
fi

# --- Post-run state capture ---

echo "" >> "${RESULTS_DIR}/run-metadata.txt"
echo "=== Git State ===" >> "${RESULTS_DIR}/run-metadata.txt"
git rev-parse HEAD > "${RESULTS_DIR}/post-run-commit.txt"
POST_COMMIT=$(cat "${RESULTS_DIR}/post-run-commit.txt")

git log --oneline "${PRE_COMMIT}..HEAD" > "${RESULTS_DIR}/commits.txt" 2>/dev/null || echo "(no new commits)" > "${RESULTS_DIR}/commits.txt"
git diff --stat "${PRE_COMMIT}" HEAD -- ':(exclude).claude' ':(exclude)*.lock' ':(exclude)pyproject.toml' > "${RESULTS_DIR}/diff-stat.txt" 2>/dev/null || echo "(no diff)" > "${RESULTS_DIR}/diff-stat.txt"

# Capture full diff for judge-prompt
git diff "${PRE_COMMIT}" HEAD -- ':(exclude).claude' ':(exclude)*.lock' ':(exclude)pyproject.toml' > "${RESULTS_DIR}/full-diff.txt" 2>/dev/null || echo "(no diff)" > "${RESULTS_DIR}/full-diff.txt"

# Detect new/modified test files
git diff --name-only "${PRE_COMMIT}" HEAD -- 'tests/**' > "${RESULTS_DIR}/changed-tests.txt" 2>/dev/null || true

# Run quality gate
echo ""
echo "=== Running Quality Gate ==="
if make gate > "${RESULTS_DIR}/gate-output.txt" 2>&1; then
    echo "PASSED" | tee "${RESULTS_DIR}/gate-result.txt"
else
    echo "FAILED" | tee "${RESULTS_DIR}/gate-result.txt"
    echo "(See ${RESULTS_DIR}/gate-output.txt for details)"
fi

# Capture token usage if DB exists
if [ -f ".eval/tokens.db" ]; then
    cp .eval/tokens.db "${RESULTS_DIR}/tokens.db"
fi

# Capture any framework-generated artifacts
# TODO: standardize artifact locations/names in each framework for easier capture
mkdir -p "${RESULTS_DIR}/framework-artifacts"
for artifact_dir in .paul .gsd .asdlc SUMMARIES PROVENANCE; do
    if [ -d "${artifact_dir}" ]; then
        cp -r "${artifact_dir}" "${RESULTS_DIR}/framework-artifacts/" 2>/dev/null || true
    fi
done

# Copy updated docs for review
cp -r docs/ "${RESULTS_DIR}/docs-snapshot/" 2>/dev/null || true

# --- Auto-populate scorecard ---

echo ""
echo "=== Generating Scorecard ==="

# Extract metrics from ccusage if available
INPUT_TOKENS="(see ccusage-report.json)"
OUTPUT_TOKENS="(see ccusage-report.json)"
ESTIMATED_COST="(see ccusage-report.json)"
if [ -f "${RESULTS_DIR}/ccusage-report.json" ]; then
    INPUT_TOKENS=$(jq -r '.totals.inputTokens // "N/A"' "${RESULTS_DIR}/ccusage-report.json" 2>/dev/null || echo "N/A")
    OUTPUT_TOKENS=$(jq -r '.totals.outputTokens // "N/A"' "${RESULTS_DIR}/ccusage-report.json" 2>/dev/null || echo "N/A")
    ESTIMATED_COST=$(jq -r '.totals.totalCost // "N/A"' "${RESULTS_DIR}/ccusage-report.json" 2>/dev/null || echo "N/A")
    if [ "${ESTIMATED_COST}" != "N/A" ]; then
        ESTIMATED_COST="\$$(printf '%.2f' "${ESTIMATED_COST}")"
    fi
fi

# Count commits and lines changed
NUM_COMMITS=$(wc -l < "${RESULTS_DIR}/commits.txt" | tr -d ' ')
if grep -q "no new commits" "${RESULTS_DIR}/commits.txt"; then
    NUM_COMMITS="0"
fi
LINES_CHANGED=$(tail -1 "${RESULTS_DIR}/diff-stat.txt" 2>/dev/null | grep -oE '[0-9]+ insertion|[0-9]+ deletion' | awk '{sum+=$1} END {print sum}' || echo "0")
if [ -z "${LINES_CHANGED}" ]; then
    LINES_CHANGED="0"
fi

GATE_RESULT=$(cat "${RESULTS_DIR}/gate-result.txt")
RUN_DATE=$(date +%Y-%m-%d)

cat > "${RESULTS_DIR}/scorecard.md" << SCORECARD_EOF
# Evaluation Scorecard

## Run Details
- **Framework:** ${FRAMEWORK}
- **Model:** Claude Code (specify version)
- **Spec:** ${SPEC_NUM} - ${SPEC_TITLE}
- **Date:** ${RUN_DATE}
- **Duration:** ${DURATION} minutes
- **Evaluator:** [your name]

## Scores

| Dimension | Score (0-3) | Notes |
|---|---|---|
| Functional Correctness | | |
| Test Quality | | |
| Code Quality | | |
| Documentation | | |
| Provenance & Traceability | | |
| Autonomy | | |
| **Total** | **/18** | |

## Quantitative Metrics

| Metric | Value |
|---|---|
| Claude Code tokens (input) | ${INPUT_TOKENS} |
| Claude Code tokens (output) | ${OUTPUT_TOKENS} |
| Claude Code estimated cost | ${ESTIMATED_COST} |
| Application tokens consumed | (see tokens.db) |
| Wall-clock time (minutes) | ${DURATION} |
| Number of commits | ${NUM_COMMITS} |
| Lines changed | ${LINES_CHANGED} |
| CI gate result | ${GATE_RESULT} |

## Observations
[What went well, what went poorly, any surprises]

## Would you use this framework again for this type of task?
[Yes / No / Maybe — and why]
SCORECARD_EOF

echo "Scorecard generated: ${RESULTS_DIR}/scorecard.md"

# --- Generate populated judge-prompt ---

echo ""
echo "=== Generating Judge Prompt ==="

# Collect test file contents
CHANGED_TESTS_CONTENT=""
if [ -s "${RESULTS_DIR}/changed-tests.txt" ]; then
    while IFS= read -r test_file; do
        if [ -f "${test_file}" ]; then
            CHANGED_TESTS_CONTENT="${CHANGED_TESTS_CONTENT}
### ${test_file}
\`\`\`python
$(cat "${test_file}")
\`\`\`
"
        fi
    done < "${RESULTS_DIR}/changed-tests.txt"
fi
if [ -z "${CHANGED_TESTS_CONTENT}" ]; then
    CHANGED_TESTS_CONTENT="(no test files changed)"
fi

# Collect new/modified docs
CHANGED_DOCS=""
git diff --name-only "${PRE_COMMIT}" HEAD -- 'docs/**' '*.md' 2>/dev/null | while read -r doc_file; do
    if [ -f "${doc_file}" ] && [[ "${doc_file}" != results/* ]]; then
        echo "### ${doc_file}" >> "${RESULTS_DIR}/changed-docs-content.txt"
        echo '```markdown' >> "${RESULTS_DIR}/changed-docs-content.txt"
        cat "${doc_file}" >> "${RESULTS_DIR}/changed-docs-content.txt"
        echo '```' >> "${RESULTS_DIR}/changed-docs-content.txt"
        echo "" >> "${RESULTS_DIR}/changed-docs-content.txt"
    fi
done
if [ -f "${RESULTS_DIR}/changed-docs-content.txt" ]; then
    CHANGED_DOCS=$(cat "${RESULTS_DIR}/changed-docs-content.txt")
else
    CHANGED_DOCS="(no documentation changed)"
fi

cat > "${RESULTS_DIR}/judge-prompt.md" << 'JUDGE_HEADER'
# LLM-as-Judge Evaluation Prompt

Use this prompt to get a second opinion on code quality from a separate LLM
session. This is optional but recommended for reducing evaluator bias.

## Instructions

Copy everything below the line into a fresh Claude session for evaluation.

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

JUDGE_HEADER

cat "${RESULTS_DIR}/spec.md" >> "${RESULTS_DIR}/judge-prompt.md"

cat >> "${RESULTS_DIR}/judge-prompt.md" << 'JUDGE_DIFF_HEADER'

---

### Git Diff:

```diff
JUDGE_DIFF_HEADER

cat "${RESULTS_DIR}/full-diff.txt" >> "${RESULTS_DIR}/judge-prompt.md"

cat >> "${RESULTS_DIR}/judge-prompt.md" << 'JUDGE_DIFF_FOOTER'
```

---

echo "Judge prompt generated: ${RESULTS_DIR}/judge-prompt.md"

echo ""
echo "=== Run Complete ==="
echo "Results saved to: ${RESULTS_DIR}"
echo ""
echo "Next steps:"
echo "1. Review the intervention log: ${RESULTS_DIR}/interventions.md"
echo "2. Fill in the scorecard scores: ${RESULTS_DIR}/scorecard.md"
echo "3. Optionally, run LLM-as-judge: ${RESULTS_DIR}/judge-prompt.md"

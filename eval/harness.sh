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

# --- Post-run state capture ---

echo "" >> "${RESULTS_DIR}/run-metadata.txt"
echo "=== Git State ===" >> "${RESULTS_DIR}/run-metadata.txt"
git rev-parse HEAD > "${RESULTS_DIR}/post-run-commit.txt"
git log --oneline "$(cat ${RESULTS_DIR}/pre-run-commit.txt)..HEAD" > "${RESULTS_DIR}/commits.txt" 2>/dev/null || echo "(no new commits)" > "${RESULTS_DIR}/commits.txt"
git diff --stat "$(cat ${RESULTS_DIR}/pre-run-commit.txt)" HEAD > "${RESULTS_DIR}/diff-stat.txt" 2>/dev/null || echo "(no diff)" > "${RESULTS_DIR}/diff-stat.txt"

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
mkdir -p "${RESULTS_DIR}/framework-artifacts"
for artifact_dir in .paul .gsd .asdlc SUMMARIES PROVENANCE; do
    if [ -d "${artifact_dir}" ]; then
        cp -r "${artifact_dir}" "${RESULTS_DIR}/framework-artifacts/" 2>/dev/null || true
    fi
done

# Copy updated docs for review
cp -r docs/ "${RESULTS_DIR}/docs-snapshot/" 2>/dev/null || true

# Copy scorecard template
cp eval/scorecard-template.md "${RESULTS_DIR}/scorecard.md"

echo ""
echo "=== Run Complete ==="
echo "Results saved to: ${RESULTS_DIR}"
echo ""
echo "Next steps:"
echo "1. Review the intervention log: ${RESULTS_DIR}/interventions.md"
echo "2. Fill in the scorecard: ${RESULTS_DIR}/scorecard.md"
echo "3. Check ccusage data: ${RESULTS_DIR}/ccusage-report.json"
echo "4. Optionally, run LLM-as-judge: see eval/judge-prompt.md"

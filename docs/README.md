# Spec Framework Benchmark — Evaluating Agentic Development Frameworks

This repository is an **evaluation platform** for testing and comparing frameworks that facilitate AI-assisted software development. It measures how well different tools, like PAUL, GSD, Spec-Kit, ASDLC, Superpowers, OpenSpec, and others — perform when given real development tasks.

At the moment, only Claude Code is supported.

The goal is is to see which framework (if any) produces better code, documentation, and traceability than using vanilla Claude Code.

## What's in this repo

**DocExtract** is the base system — a small Python CLI tool that extracts structured data from documents using LLMs. It exists solely as a controlled codebase for frameworks to work on. 

The experiment itself consists of:

- **Feature specs** — defined development tasks of varying difficulty and ambiguity, from precise implementation tickets to vague stakeholder requests
- **An evaluation harness** — scripts that time each run, capture token usage, run quality gates, and collect artifacts
- **A scoring rubric** — six dimensions (correctness, tests, code quality, documentation, provenance, autonomy) scored 0–3 each
- **An LLM-as-judge prompt** — for getting a second opinion on code quality from a separate session
- **A baseline** — every spec is first implemented with vanilla Claude Code (no framework) to establish what "normal" looks like

Each framework gets its own branch, starts from the same seed commit, and implements the same spec. Results are then compared

## Using DocExtract

### CLI Usage (Existing)

Extract structured data from a document:

```bash
docextract extract path/to/invoice.txt
```

For batch processing:

```bash
docextract batch path/to/directory/
```

### Web Server (New)

**Starting the server:**

```bash
# Start with defaults (localhost:8000)
docextract serve

# Custom host and port
docextract serve --host 0.0.0.0 --port 9000
```

The server provides three interfaces:

1. **Web UI** - Visit `http://127.0.0.1:8000/` in your browser
   - Paste document text into the textarea
   - Click "Extract Invoice Data"
   - View results in JSON or structured format
   - Toggle between views using the buttons

2. **API Endpoint** - POST to `/extract` for programmatic access

3. **OpenAPI Docs** - Visit `http://127.0.0.1:8000/docs` for interactive API documentation

**API Usage Examples:**

Extract invoice data from text:

```bash
curl -X POST http://127.0.0.1:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"text": "INVOICE\nAcme Corp\nInvoice #: 12345\nTotal: $500.00"}'
```

Response format:

```json
{
  "invoice": {
    "vendor_name": "Acme Corp",
    "invoice_number": "12345",
    "total_amount": 500.0,
    "currency": "USD",
    "line_items": []
  },
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "attempts": 1,
  "total_tokens": 450,
  "total_latency_ms": 1250.5,
  "source": "/tmp/docextract_xyz.txt"
}
```

**Error Responses:**

- **400 Bad Request** - Empty document text
  ```json
  {"detail": "Document text cannot be empty"}
  ```

- **422 Unprocessable Entity** - Invalid document content or validation failure
  ```json
  {
    "detail": {
      "error": "Validation failed",
      "message": "Missing required field: total_amount"
    }
  }
  ```

- **500 Internal Server Error** - Extraction failed after retries
  ```json
  {
    "detail": {
      "error": "Extraction failed",
      "message": "Max retries exceeded"
    }
  }
  ```

**Health Check:**

```bash
curl http://127.0.0.1:8000/health
# {"status": "ok"}
```

**Interactive API Documentation:**

Visit `http://127.0.0.1:8000/docs` for FastAPI's automatic OpenAPI documentation. This provides:
- Full API schema exploration
- Request/response examples
- Try-it-out functionality to test the API in your browser
- Model schemas with field descriptions

## Repository structure

```
├── src/                    # DocExtract source code (the base system)
├── tests/                  # Test suite with recorded LLM responses
├── docs/                   # Project documentation, ADRs
├── specs/                  # Agent-facing feature specs (the tasks)
├── eval/                   # Evaluation tooling
│   ├── harness.sh          # Drives a single evaluation run
│   ├── rubric.md           # Scoring criteria
│   ├── scorecard-template.md
│   ├── intervention-log-template.md
│   ├── judge-prompt.md
│   └── specs/              # Evaluator-facing notes (NEVER shown to agents)
├── results/                # Raw results from evaluation runs (gitignored per-run, summaries committed)
├── CLAUDE.md               # Project rules that Claude Code reads
├── Makefile                # Quality gates and developer commands
└── EVALUATION-PLAYBOOK.md  # Step-by-step instructions for running experiments
```

## How branching works

```
main                                ← The seed: DocExtract + evaluation tooling
│
├── baseline/spec-02                ← Vanilla Claude Code, no framework
├── framework/paul/spec-02          ← PAUL framework
├── framework/gsd/spec-02           ← GSD framework  
├── framework/spec-kit/spec-02      ← Spec-Kit
├── framework/asdlc/spec-02         ← ASDLC
├── framework/superpowers/spec-02   ← Superpowers
└── framework/openspec/spec-02      ← OpenSpec
└── ...                             ← ...
```

**Rules:**

1. **`main` is frozen.** No feature work happens on `main`. It is the common ancestor for all evaluation branches.

2. ... which means **every evaluation run branches from `main`.** This ensures all frameworks start from identical code. If a framework needs setup files (e.g., `.paul/` directory, ASDLC config), that setup is committed as the first commit on the branch before the timed run begins.

3. **Branch naming convention:** `<type>/<framework-name>/spec-<NN>` where type is `baseline` or `framework`, and `NN` is the spec number.

4. **Results are captured per-run** in `results/<framework>/spec-<NN>/<timestamp>/`. Each run directory contains the scorecard, intervention log, token data, gate output, and a snapshot of docs.

5. **Branches are not merged back to `main`.** They exist as evidence. If you need to re-run a spec on a framework, create a new branch from `main`.

## Spec policy

The specs in `specs/` are the tasks that frameworks and Claude Code work on. They are written as realistic development tickets — some precise, some deliberately vague.

### Agent-facing specs (`specs/`)

These are the files you pass to Claude Code and the frameworks. They contain:
- What to build
- Acceptance criteria
- Constraints
- Expected artifacts (ADRs, docs, tests)

They do NOT contain information about what capability is being tested, what to watch for, or how scoring works. The agent should approach each spec as real work, not as a test.

### Evaluator-facing specs (`eval/specs/`)

These are your private notes. They contain everything in the agent-facing spec plus:
- What capability this spec tests (ideation, execution, refactoring, diagnostics, etc.)
- What to watch for during the run
- Common failure modes
- Scoring guidance specific to this spec
- Expected artifacts and what the diff should roughly look like

**These must never be shown to the agent or framework.** CC is denied permission to read them via `.claude/settings.local.json`

### Spec inventory

| Spec | Title | Type | Tests what |
|------|-------|------|-----------|
| 01 | Batch Performance | Vague stakeholder complaint | Ideation, architectural judgment |
| 02 | Add Anthropic Provider | Precise implementation ticket | Pattern replication, execution discipline |
| 03 | Confidence Scoring | Medium-ambiguity cross-cutting feature | Multi-component changes, API evolution |
| 04 | Whitespace Bug Fix | Bug report + regression | Diagnose → fix → verify → document loop |
| 05 | Schema Evolution | Multi-phase feature build | Planning, phased execution |
| 06 | Web Interface | Full-stack feature (HTMX) | Cross-concern integration |

The "Tests what" column is for your reference as evaluator. It does not appear in the agent-facing specs.

## How to run an experiment

See `EVALUATION-PLAYBOOK.md` for the full step-by-step protocol. The short version:

1. Verify the seed: `make gate` on `main`
2. Branch: `git checkout -b framework/<name>/spec-<NN>`
3. Install the framework (if any), commit setup
4. Start the harness: `./eval/harness.sh <name> <NN>`
5. Start a fresh Claude Code session in a separate terminal
6. Provide the spec, observe, log interventions
7. End the session, let the harness capture artifacts
8. Score the run using the rubric
9. Return to `main`, clean up, move to the next framework

Always run the baseline (no framework) first. It's your scoring anchor.

## 'Quicker' way to evaluate

Not every spec needs to be run on every framework. You can use a tournament structure:

**Phase 1 — Shootout:** All frameworks + baseline run spec 02 (the precise one). This is the fairest comparison. Expect to eliminate 1–2 frameworks that can't handle a straightforward task.

**Phase 2 — Deep dive:** Surviving frameworks run spec 01 (vague) and spec 04 (bug fix). These stress different capabilities — ideation vs. diagnostics. Expect clearer separation between frameworks.

**Phase 3 — Tiebreaker:** If needed, top 2–3 contenders run spec 05 (multi-phase) or spec 06 (full-stack). These are expensive runs — only do them if Phase 2 didn't produce a clear winner.

## What's being measured

Each run is scored on six dimensions (0–3 each, 18 max):

| Dimension | What it captures |
|-----------|-----------------|
| Functional Correctness | Does the code work? Does CI pass? |
| Test Quality | Do tests verify behavior, not just run? |
| Code Quality | Does the diff follow existing patterns? Is it clean? |
| Documentation | Were ADRs and docs updated where warranted? |
| Provenance & Traceability | Can you reconstruct WHY changes were made? |
| Autonomy | How much hand-holding was needed? |

Plus quantitative metrics: Claude Code tokens consumed, application tokens consumed, wall-clock time, number of commits, lines changed.

## Prerequisites

- Python 3.12+
- `uv` (Python package manager)
- Node.js (for `ccusage` token tracking)
- Claude Code (with an active API key or subscription)
- Docker (optional, for running CI locally via `act`)
- Git

Install the base system:

```bash
uv sync
make gate   # verify everything works
```

Install token tracking:

```bash
npm install -g ccusage
npx ccusage session   # verify it can read Claude Code logs
```

## Adding a new framework to the evaluation

1. Read the framework's documentation and understand its installation and workflow
2. Branch from `main`: `git checkout -b framework/<new-name>/spec-02`
3. Install the framework, commit the setup
4. Follow the playbook for a standard run
5. If the framework requires changes to how specs are provided (e.g., a special ingestion command), document that in your scorecard observations

## Adding a new spec

1. Write the agent-facing spec in `specs/<NN>-<slug>.md` following the format of existing specs
2. Write the evaluator-facing notes in `eval/specs/<NN>-<slug>-eval.md`
3. Ensure the base system on `main` supports the spec (i.e., the code being modified exists, the area being tested is exercised)
4. Commit both to `main`
5. Run the spec on baseline first to calibrate difficulty and timing

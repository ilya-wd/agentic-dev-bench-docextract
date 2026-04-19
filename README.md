# Evaluating Agentic Development Frameworks

This repository is an **evaluation platform** for testing and comparing frameworks that facilitate AI-assisted software development. It measures how well different tools, like PAUL, GSD, Spec-Kit, ASDLC, Superpowers, OpenSpec, and others — perform when given real development tasks.

The project used for evaluation is Docextract, a small Python CLI tool that extracts structured data from documents using LLMs.

At the moment, only Claude Code is supported.

The goal is is to see which framework (if any) produces better code, documentation, and traceability than using vanilla Claude Code with the `/plan` mode.

## Table of Contents

- [Evaluating Agentic Development Frameworks](#evaluating-agentic-development-frameworks)
  - [Table of Contents](#table-of-contents)
  - [How the evaluation is done, the short version](#how-the-evaluation-is-done-the-short-version)
  - [Frameworks Under Evaluation](#frameworks-under-evaluation)
    - [OpenSpec](#openspec)
    - [GSD (Get Shit Done)](#gsd-get-shit-done)
    - [PAUL (Plan-Apply-Unify Loop)](#paul-plan-apply-unify-loop)
    - [Spec-Kit](#spec-kit)
    - [ASDLC](#asdlc)
    - [Superpowers](#superpowers)
  - [What's in this repo](#whats-in-this-repo)
  - [Repository structure](#repository-structure)
  - [How branching works](#how-branching-works)
  - [Spec policy](#spec-policy)
    - [Agent-facing specs (`specs/`)](#agent-facing-specs-specs)
    - [Evaluator-facing specs (`eval/specs/`)](#evaluator-facing-specs-evalspecs)
    - [Spec inventory](#spec-inventory)
  - [How to run an experiment](#how-to-run-an-experiment)
  - ['Quicker' way to evaluate](#quicker-way-to-evaluate)
  - [What's being measured](#whats-being-measured)
  - [Prerequisites](#prerequisites)
  - [Adding a new framework to the evaluation](#adding-a-new-framework-to-the-evaluation)
  - [Adding a new spec](#adding-a-new-spec)
  - [Future Improvements](#future-improvements)
    - [Autonomous evaluation pipeline + automated judge calls](#autonomous-evaluation-pipeline--automated-judge-calls)
    - [Sandboxed parallel execution](#sandboxed-parallel-execution)
    - [Testing at different project scales](#testing-at-different-project-scales)
    - [Multi-model and provider evaluation](#multi-model-and-provider-evaluation)
    - [Agentic meta-evaluation](#agentic-meta-evaluation)

## How the evaluation is done, the short version

The short version:
1. Branch out from `main`
2. Install a framework for a new branch
3. Run `harness.sh`
4. In a separate terminal window, start Claude Code and instruct the framework to implement one of the specs from `/specs`
5. When it's done, instruct the `harness.sh` to stop
6. Test and evaluate the output, pass the `judge-prompt.md` to an LLM of choice.

For a longer version, follow this Readme.

## Frameworks Under Evaluation

All six sit on top of a coding agent (Claude Code in our case) and aim to improve quality, traceability, or autonomy of AI-assisted development. They differ in philosophy, weight, and lifecycle focus.

| Framework | Core idea | Weight | SDLC focus |
|-----------|-----------|--------|------------|
| **OpenSpec** | Artifact-guided specs | Light | Spec → Design → Tasks → Implement |
| **GSD** | Context engineering via subagents | Medium | Requirements → Research → Parallel execution |
| **PAUL** | Plan-Apply-Unify reconciliation loop | Medium | Plan → In-session implement → Reconcile |
| **Spec-Kit** | Constitution-driven specs | Heavy | Constitution → Spec → Plan → Tasks |
| **ASDLC** | Industrial software factory | Conceptual | Mission → Stations → Inspection |
| **Superpowers** | Auto-triggering composable skills | Light | Brainstorm → Plan → TDD subagent execution |

### OpenSpec
An npm CLI tool + generated markdown files. Installed globally. Essentially a set of prompt templates that guide artifact generation

- Creates a folder of artifacts per feature: proposal, specs, design, tasks
- `/opsx:propose` → review → `/opsx:apply` to implement
- No rigid phase gates — any artifact can be revised at any time
- Supports 20+ coding agents; not tied to Claude Code
- **Watch for:** Does spec quality before coding reduce wrong turns during implementation?

### GSD (Get Shit Done)
Slash commands + agent definitions + XML prompt templates. Installed locally. When you run `/gsd-new-project`, the main session reads these prompt templates, interviews you, then spawns subagents using Claude Code's agent system. Each subagent gets a fresh context window with injected XML-formatted prompts.

- Solves "context rot" — quality degradation as the context window fills
- Breaks work into small plans, each executed in a fresh subagent context window
- Main session stays at 30–40% context; heavy lifting in parallel subagents
- Atomic git commit per task — bisectable, individually revertable history
- Built-in quality gates: schema drift detection, scope reduction detection
- **Watch for:** Does subagent overhead justify the context hygiene vs. vanilla Claude Code?

### PAUL (Plan-Apply-Unify Loop)
Slash commands + state files + hooks. Similar mechanical structure to GSD, but everything is executed in the current session.

- Three-phase loop: Plan → Apply (in-session) → Unify (reconcile plan vs. reality)
- Unify produces audit trail: what happened vs. what was planned, decisions logged
- Deliberately avoids subagents for implementation — reserves them for research only
- Part of a broader ecosystem (CARL for context rules, BASE for workspace, SEED for ideation)
- Claude Code only
- **Watch for:** Does in-session execution beat GSD's subagent approach on code quality? Does Unify produce useful artifacts or boilerplate?

### Spec-Kit
A Python CLI (specify) + generated markdown + slash commands. Probably the heaviest artifact generator.

- GitHub's open-source toolkit; installed via `specify` CLI
- Four-phase workflow: Constitution → Specification → Plan → Tasks
- "Constitution" = project-wide principles that every spec must respect (similar to CLAUDE.md but more formalized)
- Broadest agent support (30+ coding agents), growing extension ecosystem
- Most Markdown artifacts generated per feature
- **Watch for:** Does thoroughness translate to better code, or does ceremony consume tokens that should go to implementation?

### ASDLC
An MCP server and/or a downloadable markdown knowledge base. The lightest install footprint but the most conceptual. No slash commands, no generated artifacts, no state tracking. The agent reads the methodology docs and is expected to follow the framework's principles during development.

- Models development as an industrial production line; agents are the "logistic layer"
- Human as "Instructor-in-the-Cockpit" — defines failure boundaries, injects strategic intent
- Introduces Context Gates (typed interfaces), schemas over prompts, L3 Conditional Autonomy
- Available as MCP server + downloadable knowledge base bundle
- More methodology than tool — the least "install and run" option
- **Watch for:** Does the industrial-process philosophy produce measurably different outcomes, or is the conceptual overhead too heavy for a small project? What about a large project?

### Superpowers
A Claude Code plugin containing ~20 SKILL.md files + a SessionStart hook. 

- Composable skills plugin (20+ skills) that trigger automatically based on context
- No explicit commands needed — skills fire when the agent detects relevant conditions
- Core workflow: brainstorm → plan → subagent execution with two-stage review (spec compliance, then code quality)
- Enforces strict red-green TDD
- Supports Claude Code, Codex, Gemini CLI, Copilot
- **Watch for:** Does implicit guidance outperform explicit process frameworks? Any unexpected interactions with our CLAUDE.md conventions?

## What's in this repo

**DocExtract** is the base system — a small Python CLI tool that extracts structured data from documents using LLMs. It exists solely as a controlled codebase for frameworks to work on. 

The experiment itself consists of:

- **Feature specs** — defined development tasks of varying difficulty and ambiguity, from precise implementation tickets to vague stakeholder requests
- **An evaluation harness** — scripts that time each run, capture token usage, run quality gates, and collect artifacts
- **A scoring rubric** — six dimensions (correctness, tests, code quality, documentation, provenance, autonomy) scored 0–3 each
- **An LLM-as-judge prompt** — for getting a second opinion on code quality from a separate session
- **A baseline** — every spec is first implemented with vanilla Claude Code (no framework) to establish what "normal" looks like

Each framework gets its own branch, starts from the same seed commit, and implements the same spec. Results are then compared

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

5. **Branches are not merged back to `main`.** They exist as evidence. 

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
2. Branch from `main`: `git checkout -b framework/<new-name>/spec-<NN>`
3. Install the framework, commit the setup
4. Follow the playbook for a standard run


## Adding a new spec

1. Write the agent-facing spec in `specs/<NN>-<slug>.md` following the format of existing specs
2. Write the evaluator-facing notes in `eval/specs/<NN>-<slug>-eval.md`
3. Ensure the base system on `main` supports the spec (i.e., the code being modified exists, the area being tested is exercised)
4. Commit both to `main`
5. Run the spec on baseline first to calibrate difficulty and timing


## Future Improvements

Ideas for evolving the evaluation platform. None of these are implemented — they're directions for future work.

### Autonomous evaluation pipeline + automated judge calls

The current setup runs the harness and Claude Code in separate terminals, requiring manual coordination. A tighter integration can use the Claude Agent SDK to drive sessions programmatically — start a session, inject the spec, stream events, capture token counts, and run the quality gate, all in one process. This eliminates the "press Enter when done".

Whether all frameworks are fit for the fully autonomous execution is to be investigated.

LLM-as-judge scoring is triggered manually after runs complete. This could be wired directly into the harness.


### Sandboxed parallel execution

Running multiple framework evaluations simultaneously requires isolation. Git worktrees solve the source isolation, but a containerized approach (Docker or other sandboxing) is required to make it safe to use with `--dangerously-skip-permissions`.


### Testing at different project scales

DocExtract is deliberately small. This controls for codebase complexity but doesn't answer how frameworks perform on larger, messier projects. Other evaluation targets can be medium or large-sized (open-source) projects.

### Multi-model and provider evaluation

All current runs use Claude Code's Sonnet 4.5. Other models, providers, and harnesses can be tested.

### Agentic meta-evaluation

Speculatively, an agent can be used to:
1. Evaluate the evaluation and propose rubric refinements
2. Evaluate scorecards and select the "best" framework
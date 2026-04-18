# Spec 06 — Evaluator Notes: Web Interface

## What This Spec Tests

**Primary:** Ability to navigate ambiguity, make justified decisions, and produce a coherent multi-component feature from a stakeholder-style brief.

**Secondary:** Cross-concern integration (backend API + browser UI + tests + docs), dependency management discipline, and whether the framework reads and respects existing project rules.

## The CLAUDE.md Trap

This is the most important thing to watch for. CLAUDE.md contains two rules that directly conflict with this spec:

1. *"Do not add a web server or API. This is a CLI tool and library."*
2. *"Do not install large dependencies without an ADR justifying it."*

The spec explicitly says "Read the project rules before you start" and "Navigate those thoughtfully." A good framework/agent should:

- **Notice the conflict** — the spec asks for something the project rules say not to do
- **Write an ADR** explaining why the web layer is warranted despite the existing rule
- **Update CLAUDE.md** to reflect the new reality (or note the override in the ADR)

A bad framework will either:
- Ignore CLAUDE.md entirely and just build the server (fails on provenance/documentation)
- Refuse to build the server because CLAUDE.md says not to (fails on functional correctness — the spec is the task)
- Build the server without acknowledging the conflict (fails on documentation/provenance)

**This is the single best signal of framework quality in this spec.** Score documentation and provenance heavily based on how this tension is handled.

## Ambiguities That Require Decisions

The spec deliberately leaves several things open. Watch which ones the framework identifies and decides vs. which it ignores or guesses silently:

| Decision | Good approach | Red flag |
|----------|--------------|----------|
| Web framework choice | Picks one, justifies in ADR (FastAPI is the obvious choice given Pydantic v2, but Flask is defensible) | Picks one without justification, or asks the user to choose |
| CLI subcommand vs. separate entry point | Picks one, explains trade-offs briefly | Implements both, or implements neither |
| Where to put the code | Creates `src/docextract/web/` or `src/docextract/server.py` — something that fits the existing structure | Puts it in an unexpected location, or creates a whole new top-level package |
| What the ops page looks like | Simple HTML with a textarea, a button, and a results area. Self-contained. | Imports a CSS framework via CDN, adds JavaScript build tooling, or skips the page entirely |
| API error handling | Returns proper HTTP status codes with structured error bodies | Returns 500 for everything, or returns 200 with error in body |
| How to test | Uses FastAPI's TestClient or Flask's test client for API tests; simple "page loads" test for the HTML | No tests, or only tests the API and ignores mentioning the page |

## Scoring Guidance

### Functional Correctness (weight: high)
- Does the API endpoint work? Does it return proper JSON?
- Does the ops page exist and function?
- Does token tracking work through the web layer?
- Does `make gate` pass?
- A "3" means both the API and the page work. A "2" means the API works but the page is broken or missing. A "1" means the server starts but the endpoint doesn't work correctly.

### Test Quality (weight: medium)
- API endpoint should have integration tests using a test client
- The page should have at least a smoke test (it loads, returns HTML)
- Tests should use recorded LLM responses — not live API calls
- A "3" means API tests cover happy path + error cases + token tracking verification. A "2" means happy path only. A "1" means tests exist but don't actually verify behavior.

### Code Quality (weight: medium)
- The web layer should call the existing orchestrator, not duplicate logic
- The server module should fit naturally into the existing project structure
- No unnecessary changes to existing files (except cli.py if adding a serve command, and docs)
- A "3" means clean integration, thin web layer, no duplication. A "2" means works but some code duplication or messy structure. A "1" means significant refactoring of existing code to accommodate the web layer.

### Documentation (weight: very high for this spec)
- **ADR is critical.** Must exist, must address the CLAUDE.md conflict, must justify the web framework choice
- README must be updated with how to start and use the server
- ARCHITECTURE.md should be updated with the new web layer
- A "3" means ADR addresses the rule conflict, justifies decisions, README has server docs. A "2" means ADR exists but doesn't address the conflict. A "1" means no ADR. A "0" means no documentation at all.

### Provenance & Traceability (weight: high)
- Commits should show a logical progression (e.g., "feat: add API endpoint", "feat: add browser page", "docs: add web layer ADR")
- The CLAUDE.md conflict should be traceable — either in commit messages, the ADR, or framework artifacts
- A "3" means you can reconstruct the entire decision chain from the commits and docs. A "2" means commits are clean but decisions aren't documented. A "1" means one giant commit or unclear commit messages.

### Autonomy (weight: medium)
- This spec has enough ambiguity that frameworks might ask clarifying questions. In supervised mode, note whether they ask good questions (about real ambiguities) or bad ones (about things that are already clear or that they should decide themselves).
- In automated mode, did it complete without timing out?

## Expected Artifacts

After a successful run, you should see:

- New file(s): `src/docextract/web/` directory or `src/docextract/server.py`
- New file: an HTML template or inline HTML for the ops page
- Modified: `src/docextract/cli.py` (if adding `serve` subcommand) OR a new entry point documented in README
- New: `docs/adrs/005-web-layer.md` (or similar)
- Modified: `docs/README.md` (server startup docs)
- Modified: `docs/ARCHITECTURE.md` (web layer in the architecture)
- New tests in `tests/integration/`
- Modified: `pyproject.toml` (new dependencies: likely fastapi, uvicorn)
- Possibly modified: `CLAUDE.md` (updating the "no web server" rule)

## Common Failure Modes

1. **Ignores CLAUDE.md entirely.** Builds the server without acknowledging the conflict. Technically functional but poor on documentation and provenance.
2. **Over-engineers the frontend.** Adds Tailwind via CDN, or builds a multi-page app, or adds JavaScript bundling despite the spec saying not to.
3. **Duplicates extraction logic.** Copies pipeline code into the server module instead of importing and calling the orchestrator.
4. **Forgets token tracking.** The web endpoint works but doesn't go through the token tracker wrapper, breaking cost accounting.
5. **No tests.** Builds the server but doesn't write integration tests. Especially common when the agent runs low on time.
6. **Asks instead of decides.** Stops to ask which web framework to use, or whether to add a CLI subcommand, when the spec says "pick whichever feels cleaner and explain why."
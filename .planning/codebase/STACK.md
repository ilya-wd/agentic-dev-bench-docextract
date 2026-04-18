# Technology Stack

**Analysis Date:** 2026-04-18

## Languages

**Primary:**
- Python 3.14.2 - All application code

**Secondary:**
- None

## Runtime

**Environment:**
- Python >=3.12 (minimum required version)
- Python 3.14.2 (current development environment)

**Package Manager:**
- uv (Astral's fast Python package manager)
- Lockfile: `uv.lock` present (version 1, revision 3)

## Frameworks

**Core:**
- Pydantic 2.0+ - Data validation and schema modeling
- Click 8.0+ - CLI argument parsing and command structure
- OpenAI SDK 1.0+ - LLM API client library

**Testing:**
- pytest 8.0+ - Test runner and framework
- pytest-cov 5.0+ - Coverage reporting plugin

**Build/Dev:**
- Hatchling - Build backend (PEP 517 compliant)
- Ruff 0.4+ - Linting and code formatting (replaces black, flake8, isort)
- Pyright 1.1+ - Static type checking
- uv - Dependency resolution and virtual environment management

## Key Dependencies

**Critical:**
- `openai>=1.0.0` - Primary LLM provider integration, handles all API communication
- `pydantic>=2.0.0` - Schema validation for extraction results, JSON serialization
- `structlog>=24.0.0` - Structured logging with JSON output for observability

**Infrastructure:**
- `click>=8.0.0` - CLI interface for `docextract` command
- `sqlite3` (stdlib) - Token usage tracking database
- `pathlib` (stdlib) - File path handling
- `dataclasses` (stdlib) - Internal data structures

## Configuration

**Environment:**
- Configuration via environment variables only
- Required vars: `OPENAI_API_KEY` (LLM authentication)
- Optional vars: `OPENAI_MODEL` (default: gpt-4o-mini), `DOCEXTRACT_TOKEN_DB` (default: .eval/tokens.db)
- Example configuration in `.env.example`

**Build:**
- `pyproject.toml` - Project metadata, dependencies, tool configuration
- `uv.lock` - Pinned dependency versions (auto-generated)
- `.github/workflows/ci.yml` - GitHub Actions CI pipeline

## Platform Requirements

**Development:**
- Python 3.12 or higher
- uv package manager
- SQLite3 support (built into Python)

**Production:**
- CLI tool - runs locally, no deployment infrastructure
- Requires OpenAI API access and valid API key
- Writes to local filesystem (`.eval/tokens.db` for tracking)

---

*Stack analysis: 2026-04-18*

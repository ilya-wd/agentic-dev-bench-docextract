# Coding Conventions

**Analysis Date:** 2026-04-18

## Naming Patterns

**Files:**
- Module files: `snake_case.py` (e.g., `token_tracker.py`, `openai_provider.py`)
- Test files: `test_<module>.py` (e.g., `test_validator.py`, `test_tools.py`)
- Package directories: `lowercase` without separators (e.g., `docextract`, `observability`)

**Functions:**
- `snake_case` for all functions and methods
- Private functions prefixed with `_` (e.g., `_extract_json()`, `_configure_once()`, `_format_validation_errors()`)
- Action-oriented verbs: `get_logger()`, `validate()`, `read()`, `extract()`

**Variables:**
- `snake_case` for all variables
- Module-level constants: `SCREAMING_SNAKE_CASE` (e.g., `EXTRACTION_SYSTEM_PROMPT`, `_DEFAULT_DB_PATH`)
- Private module constants prefixed with `_` (e.g., `_READERS`, `_configured`, `_COST_PER_INPUT_TOKEN`)

**Types:**
- Classes: `PascalCase` (e.g., `LLMClient`, `DocumentReader`, `TokenTracker`)
- Exceptions: `PascalCase` ending in `Error` (e.g., `ExtractionError`, `ValidationError`, `DocumentReadError`)
- Dataclasses: `PascalCase` (e.g., `ExtractionResult`, `LLMResponse`, `DocumentContent`)

## Code Style

**Formatting:**
- Tool: Ruff (`ruff format`)
- Line length: 100 characters (configured in `pyproject.toml`)
- Target version: Python 3.12+

**Linting:**
- Tool: Ruff (`ruff check`)
- Rules enabled: E (pycodestyle errors), F (pyflakes), I (import sorting), UP (pyupgrade)
- Commands: `make lint` (check), `make format` (auto-fix)

**Type Checking:**
- Tool: Pyright
- Mode: `basic` type checking
- Command: `make typecheck`
- All source files in `src/` are type-checked
- Generic type syntax: Uses modern Python 3.12+ generics (e.g., `validate[T: BaseModel]`)

## Import Organization

**Order:**
1. Standard library imports (grouped)
2. Third-party imports (grouped)
3. Local application imports (grouped)
4. Blank line between each group

**Example Pattern:**
```python
import json
import os
from pathlib import Path

import click

from docextract.llm.token_tracker import TokenTracker
from docextract.pipeline.orchestrator import Orchestrator
```

**Path Aliases:**
- None detected — uses fully qualified imports from `docextract` package root
- All imports reference `docextract.*` as the base package

**Import Style:**
- Explicit imports preferred: `from docextract.llm.base import LLMClient, LLMResponse`
- Module imports for external libraries: `import structlog`, `import openai`
- Avoid `import *` — all imports are explicit

## Error Handling

**Patterns:**
- Custom exception classes for domain errors
- Exceptions inherit from `Exception` with descriptive names
- Error messages stored in `.message` attribute (e.g., `ValidationError.message`)
- Chain exceptions using `from exc` to preserve stack traces
- Try-except-raise pattern for wrapping provider errors

**Exception Hierarchy:**
```python
# Custom exceptions per layer
ExtractionError         # Pipeline layer
ValidationError         # Validation layer
DocumentReadError       # Tool layer
LLMProviderError       # LLM layer
```

**Error Chaining Example:**
```python
try:
    return model_class.model_validate_json(json_str)
except PydanticValidationError as exc:
    message = _format_validation_errors(exc)
    raise ValidationError(message) from exc
```

## Logging

**Framework:** structlog

**Configuration:**
- JSON output format (structured logging)
- ISO timestamp format
- Log level field included
- Logger name included
- Output to stderr

**Patterns:**
- Get logger: `log = get_logger(__name__)`
- Structured context: `log.info("event_name", key=value, session_id=session_id)`
- Event-based logging: Each log call has an event identifier (e.g., `"extraction_start"`, `"validation_failure"`)
- Context fields: Always include `session_id` for request tracing

**Example:**
```python
log.info("extraction_start", session_id=session_id, source=source)
log.warning("validation_failure", session_id=session_id, attempt=attempt, error=exc.message)
log.error("extraction_failed", session_id=session_id, attempts=attempt, error=exc.message)
```

**Operational Output:**
- Use Click's `click.echo()` for user-facing output
- Never use `print()` for operational messages
- Use `err=True` parameter for non-JSON output (e.g., `click.echo(msg, err=True)`)

## Comments

**When to Comment:**
- Docstrings for all public classes and methods (using triple quotes)
- Complex algorithms requiring explanation (e.g., JSON extraction in `_extract_json()`)
- Module-level docstrings for test files explaining purpose
- No inline comments for obvious code — code should be self-documenting

**JSDoc/TSDoc:**
- Not applicable (Python codebase)
- Docstrings follow standard Python conventions (brief description, no formal format)

**Example Docstrings:**
```python
def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Return a structured logger bound to the given name."""
    
class LLMClient(ABC):
    """Abstract base class for LLM providers."""
```

## Function Design

**Size:**
- Small, focused functions (typically 10-30 lines)
- Complex logic extracted to private helper functions (e.g., `_extract_json()`, `_format_validation_errors()`)
- Main orchestration functions can be longer (e.g., `Orchestrator.extract()` is ~85 lines)

**Parameters:**
- Type hints required for all parameters
- Use `|` for union types (modern Python syntax, e.g., `str | None`)
- Keyword-only args with `**kwargs: object` for extensibility
- Default values defined in signature (e.g., `max_retries: int = 2`)

**Return Values:**
- Type hints required for all return types
- Return `None` explicitly typed when no value returned (e.g., `-> None`)
- Return dataclasses for complex results (e.g., `ExtractionResult`, `LLMResponse`)
- Use `| None` for optional returns (e.g., `due_date: date | None`)

**Example:**
```python
def complete(
    self,
    system_prompt: str,
    user_prompt: str,
    caller: str = "unknown",
    session_id: str = "",
    **kwargs: object,
) -> LLMResponse:
```

## Module Design

**Exports:**
- Public API exported via `__init__.py` files
- Each package has `__init__.py` that imports key symbols
- Example: `from docextract.llm.base import LLMClient, LLMResponse`

**Barrel Files:**
- Package `__init__.py` files serve as barrel files
- Re-export core abstractions for convenience
- Example from `src/docextract/pipeline/__init__.py`:
```python
from docextract.pipeline.orchestrator import ExtractionError, ExtractionResult, Orchestrator
from docextract.pipeline.validator import ValidationError, validate
```

**Module Organization:**
- One primary class per module (e.g., `TokenTracker` in `token_tracker.py`)
- Related exceptions defined in same module as primary class
- Helper functions prefixed with `_` and placed at module bottom
- Abstract base classes in `base.py` files (e.g., `llm/base.py`, `tools/base.py`)

---

*Convention analysis: 2026-04-18*

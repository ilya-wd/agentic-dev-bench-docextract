import json
from typing import Any

from pydantic import BaseModel
from pydantic import ValidationError as PydanticValidationError


class ValidationError(Exception):
    """Raised when LLM output fails schema validation."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


def validate[T: BaseModel](json_str: str, model_class: type[T]) -> T:
    """Validate a JSON string against a Pydantic model.

    Returns the model instance on success, raises ValidationError on failure.
    """
    try:
        return model_class.model_validate_json(json_str)
    except PydanticValidationError as exc:
        message = _format_validation_errors(exc)
        raise ValidationError(message) from exc
    except (json.JSONDecodeError, ValueError) as exc:
        raise ValidationError(f"Invalid JSON: {exc}") from exc


def _format_validation_errors(exc: PydanticValidationError) -> str:
    lines = ["Validation errors:"]
    for error in exc.errors():
        loc = " -> ".join(str(p) for p in error["loc"]) if error["loc"] else "root"
        lines.append(f"  - {loc}: {error['msg']} (got {_describe_input(error)})")
    return "\n".join(lines)


def _describe_input(error: Any) -> str:
    inp = error.get("input")
    if inp is None:
        return "missing"
    if isinstance(inp, str) and len(inp) > 50:
        return repr(inp[:50] + "...")
    return repr(inp)

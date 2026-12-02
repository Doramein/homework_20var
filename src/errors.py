"""Custom exception classes for configuration translation errors."""

from typing import Optional


class ConfigError(Exception):
    """Base exception for configuration parsing and translation errors."""


class ConfigSyntaxError(ConfigError):
    """Exception raised when input text violates language syntax."""

    def __init__(
        self,
        detail: str,
        line: Optional[int] = None,
        column: Optional[int] = None,
    ) -> None:
        """Initialize syntax error with optional line and column location."""
        self.detail = detail
        self.line = line
        self.column = column
        if line is not None and column is not None:
            message = f"Syntax error at line {line}, column {column}: {detail}"
        else:
            message = f"Syntax error: {detail}"
        super().__init__(message)


class ConfigSemanticError(ConfigError):
    """Exception raised on undefined or duplicate constant names."""

"""Input validation module for file and argument validation.

This module provides validation for file paths, extensions, sizes,
and other input parameters to ensure only valid inputs are processed.
"""

import os
import mimetypes
from pathlib import Path
from typing import Optional
from dataclasses import dataclass


SUPPORTED_EXTENSIONS = {".py", ".js", ".ts", ".jsx", ".tsx"}
SUPPORTED_MIME_TYPES = {
    "text/x-python",
    "text/x-python-script",
    "application/javascript",
    "text/javascript",
    "text/typescript",
    "text/x-csrc",
    "text/x-c++src",
}

DEFAULT_MAX_SIZE_KB = 500


@dataclass
class ValidationResult:
    """Result of input validation."""
    is_valid: bool
    file_path: Optional[Path]
    file_type: Optional[str]
    warnings: list[str]
    errors: list[str]


class InputValidator:
    """Validates input files and arguments for the refactoring process."""

    def __init__(self, max_size_kb: int = DEFAULT_MAX_SIZE_KB) -> None:
        self.max_size_kb = max_size_kb
        self.supported_extensions = SUPPORTED_EXTENSIONS.copy()

    def validate_file(self, file_path: str) -> ValidationResult:
        """Validate a file path and its contents.

        Args:
            file_path: Path to the file to validate.

        Returns:
            ValidationResult with validation status and details.
        """
        warnings = []
        errors = []
        path = None
        file_type = None

        if not file_path:
            errors.append("File path is required")
            return ValidationResult(False, None, None, warnings, errors)

        try:
            path = Path(file_path).resolve()
        except (ValueError, OSError) as e:
            errors.append(f"Invalid file path: {e}")
            return ValidationResult(False, None, None, warnings, errors)

        if not path.exists():
            errors.append(f"File does not exist: {path}")
            return ValidationResult(False, path, None, warnings, errors)

        if not path.is_file():
            errors.append(f"Path is not a file: {path}")
            return ValidationResult(False, path, None, warnings, errors)

        if not os.access(path, os.R_OK):
            errors.append(f"File is not readable: {path}")
            return ValidationResult(False, path, None, warnings, errors)

        file_ext = path.suffix.lower()
        if file_ext not in self.supported_extensions:
            errors.append(
                f"Unsupported file extension: {file_ext}. "
                f"Supported: {', '.join(sorted(self.supported_extensions))}"
            )
            return ValidationResult(False, path, None, warnings, errors)

        mime_type, _ = mimetypes.guess_type(str(path))
        if mime_type and mime_type not in SUPPORTED_MIME_TYPES:
            warnings.append(f"Unexpected MIME type: {mime_type}")

        file_size = path.stat().st_size
        file_size_kb = file_size / 1024

        if file_size_kb > self.max_size_kb:
            errors.append(
                f"File size ({file_size_kb:.1f}KB) exceeds maximum "
                f"({self.max_size_kb}KB)"
            )
            return ValidationResult(False, path, None, warnings, errors)

        if file_size == 0:
            errors.append("File is empty")
            return ValidationResult(False, path, None, warnings, errors)

        file_type = file_ext

        if file_size_kb > self.max_size_kb * 0.8:
            warnings.append(
                f"File is large ({file_size_kb:.1f}KB). "
                "Processing may take longer."
            )

        return ValidationResult(
            is_valid=True,
            file_path=path,
            file_type=file_type,
            warnings=warnings,
            errors=errors
        )

    def validate_output_path(self, output_path: str, create_dir: bool = True) -> ValidationResult:
        """Validate an output file path.

        Args:
            output_path: Path to the output file.
            create_dir: Whether to create the directory if it doesn't exist.

        Returns:
            ValidationResult with validation status.
        """
        warnings = []
        errors = []

        if not output_path:
            errors.append("Output path is required")
            return ValidationResult(False, None, None, warnings, errors)

        try:
            path = Path(output_path).resolve()
        except (ValueError, OSError) as e:
            errors.append(f"Invalid output path: {e}")
            return ValidationResult(False, None, None, warnings, errors)

        parent_dir = path.parent
        if not parent_dir.exists():
            if create_dir:
                try:
                    parent_dir.mkdir(parents=True, exist_ok=True)
                except OSError as e:
                    errors.append(f"Cannot create output directory: {e}")
                    return ValidationResult(False, path, None, warnings, errors)
            else:
                errors.append(f"Output directory does not exist: {parent_dir}")
                return ValidationResult(False, path, None, warnings, errors)

        if path.exists() and not os.access(path, os.W_OK):
            errors.append(f"Output file is not writable: {path}")
            return ValidationResult(False, path, None, warnings, errors)

        file_ext = path.suffix.lower()
        if file_ext not in self.supported_extensions:
            warnings.append(f"Output file extension {file_ext} not in supported list")

        return ValidationResult(
            is_valid=True,
            file_path=path,
            file_type=file_ext,
            warnings=warnings,
            errors=errors
        )


def create_validator(max_size_kb: int = DEFAULT_MAX_SIZE_KB) -> InputValidator:
    """Factory function to create an InputValidator.

    Args:
        max_size_kb: Maximum file size in KB.

    Returns:
        A new InputValidator instance.
    """
    return InputValidator(max_size_kb=max_size_kb)

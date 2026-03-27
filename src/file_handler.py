"""File handling module for reading and writing code files.

This module provides a clean interface for file operations including
reading source files, writing refactored output, and generating reports.
"""

import os
import shutil
from pathlib import Path
from typing import Optional
from dataclasses import dataclass


@dataclass
class FileContent:
    """Represents the content of a file."""
    path: Path
    content: str
    encoding: str
    size_bytes: int


class FileHandler:
    """Handles file read and write operations with proper error handling."""

    DEFAULT_ENCODING = "utf-8"
    FALLBACK_ENCODINGS = ["utf-8", "latin-1", "cp1252"]

    def read_file(self, file_path: Path) -> FileContent:
        """Read content from a file.

        Args:
            file_path: Path to the file to read.

        Returns:
            FileContent object containing the file data.

        Raises:
            FileNotFoundError: If the file does not exist.
            PermissionError: If the file is not readable.
            UnicodeDecodeError: If the file cannot be decoded.
        """
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        if not file_path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")

        content = self._read_with_encoding_fallback(file_path)
        size_bytes = file_path.stat().st_size

        return FileContent(
            path=file_path,
            content=content,
            encoding=self.DEFAULT_ENCODING,
            size_bytes=size_bytes
        )

    def _read_with_encoding_fallback(self, file_path: Path) -> str:
        """Try reading with multiple encodings.

        Args:
            file_path: Path to the file to read.

        Returns:
            File content as string.

        Raises:
            UnicodeDecodeError: If all encoding attempts fail.
        """
        for encoding in self.FALLBACK_ENCODINGS:
            try:
                with open(file_path, "r", encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue

        raise UnicodeDecodeError(
            "utf-8",
            b"",
            0,
            1,
            f"Could not decode file with any supported encoding: {file_path}"
        )

    def write_file(
        self,
        file_path: Path,
        content: str,
        create_backup: bool = False,
        backup_suffix: str = ".bak"
    ) -> None:
        """Write content to a file.

        Args:
            file_path: Path to write to.
            content: Content to write.
            create_backup: Whether to create a backup of existing file.
            backup_suffix: Suffix for backup file.

        Raises:
            PermissionError: If the file cannot be written.
            OSError: If directory cannot be created.
        """
        if create_backup and file_path.exists():
            backup_path = file_path.with_suffix(file_path.suffix + backup_suffix)
            shutil.copy2(file_path, backup_path)

        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, "w", encoding=self.DEFAULT_ENCODING) as f:
            f.write(content)

    def generate_output_path(
        self,
        input_path: Path,
        output_dir: Optional[Path] = None,
        suffix: str = "_refactored",
        force_extension: Optional[str] = None
    ) -> Path:
        """Generate an output path based on input path.

        Args:
            input_path: Original input file path.
            output_dir: Optional output directory.
            suffix: Suffix to add to filename.
            force_extension: Optional extension override.

        Returns:
            Generated output path.
        """
        stem = input_path.stem
        if force_extension:
            extension = force_extension if force_extension.startswith(".") else f".{force_extension}"
        else:
            extension = input_path.suffix

        new_stem = f"{stem}{suffix}"
        filename = f"{new_stem}{extension}"

        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            return output_dir / filename

        return input_path.parent / filename

    def generate_report_path(self, input_path: Path, output_dir: Optional[Path] = None) -> Path:
        """Generate a report file path.

        Args:
            input_path: Original input file path.
            output_dir: Optional output directory.

        Returns:
            Generated report path.
        """
        stem = input_path.stem
        report_filename = f"{stem}_report.md"

        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            return output_dir / report_filename

        return input_path.parent / report_filename


def create_file_handler() -> FileHandler:
    """Factory function to create a FileHandler instance.

    Returns:
        A new FileHandler instance.
    """
    return FileHandler()

"""Output writer module for saving refactored code and reports.

This module handles writing the refactored code and optional
change reports to files.
"""

from pathlib import Path
from typing import Optional
from .file_handler import FileHandler, create_file_handler


class OutputWriter:
    """Handles writing refactored code and reports to files."""

    def __init__(self, file_handler: Optional[FileHandler] = None) -> None:
        self.file_handler = file_handler or create_file_handler()

    def write_refactored_code(
        self,
        output_path: Path,
        content: str,
        create_backup: bool = True
    ) -> Path:
        """Write refactored code to a file.

        Args:
            output_path: Path to write the refactored code.
            content: Refactored code content.
            create_backup: Whether to create a backup.

        Returns:
            Path to the written file.

        Raises:
            OSError: If writing fails.
        """
        self.file_handler.write_file(
            output_path,
            content,
            create_backup=create_backup
        )
        return output_path

    def write_report(self, output_path: Path, content: str) -> Path:
        """Write a change report to a file.

        Args:
            output_path: Path to write the report.
            content: Report content.

        Returns:
            Path to the written report.

        Raises:
            OSError: If writing fails.
        """
        self.file_handler.write_file(output_path, content, create_backup=False)
        return output_path

    def generate_default_output_path(
        self,
        input_path: Path,
        output_dir: Optional[Path] = None
    ) -> Path:
        """Generate a default output path for refactored code.

        Args:
            input_path: Original input file path.
            output_dir: Optional output directory.

        Returns:
            Generated output path.
        """
        return self.file_handler.generate_output_path(input_path, output_dir)

    def generate_default_report_path(
        self,
        input_path: Path,
        output_dir: Optional[Path] = None
    ) -> Path:
        """Generate a default report path.

        Args:
            input_path: Original input file path.
            output_dir: Optional output directory.

        Returns:
            Generated report path.
        """
        return self.file_handler.generate_report_path(input_path, output_dir)


def create_output_writer() -> OutputWriter:
    """Factory function to create an OutputWriter.

    Returns:
        A new OutputWriter instance.
    """
    return OutputWriter()

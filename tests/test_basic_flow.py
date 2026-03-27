"""Basic tests for the Clean Code Bot.

These tests verify core functionality including validation,
security, and file handling.
"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

from src.security import SecurityManager, create_security_manager
from src.validator import InputValidator, create_validator
from src.file_handler import FileHandler, create_file_handler
from src.prompt_builder import PromptBuilder, create_prompt_builder


class TestSecurityManager:
    """Tests for the SecurityManager class."""

    def test_validate_and_sanitize_empty_content(self):
        """Test that empty content is rejected."""
        manager = create_security_manager()
        result = manager.validate_and_sanitize("")

        assert not result.is_safe
        assert "empty" in result.errors[0].lower()

    def test_validate_and_sanitize_valid_content(self):
        """Test that valid content passes validation."""
        manager = create_security_manager()
        content = "def hello():\n    print('Hello, World!')"
        result = manager.validate_and_sanitize(content)

        assert result.is_safe
        assert len(result.errors) == 0

    def test_validate_and_sanitize_oversized_content(self):
        """Test that oversized content is rejected."""
        manager = create_security_manager()
        large_content = "x" * (600 * 1024)
        result = manager.validate_and_sanitize(large_content, max_size_kb=500)

        assert not result.is_safe
        assert "size" in result.errors[0].lower()

    def test_wrap_code_for_prompt(self):
        """Test code wrapping with delimiters."""
        manager = create_security_manager()
        code = "def test(): pass"
        wrapped = manager.wrap_code_for_prompt(code, "python")

        assert "<<<CODE_START>>>" in wrapped
        assert "<<<CODE_END>>>" in wrapped
        assert "LANGUAGE: python" in wrapped
        assert code in wrapped

    def test_estimate_tokens(self):
        """Test token estimation."""
        manager = create_security_manager()
        content = "a" * 1000
        tokens = manager.estimate_tokens(content)

        assert tokens == 250


class TestInputValidator:
    """Tests for the InputValidator class."""

    def test_validate_nonexistent_file(self):
        """Test validation of nonexistent file."""
        validator = create_validator()
        result = validator.validate_file("/nonexistent/file.py")

        assert not result.is_valid
        assert any("not exist" in e.lower() for e in result.errors)

    def test_validate_valid_python_file(self):
        """Test validation of valid Python file."""
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False,
            encoding="utf-8"
        ) as f:
            f.write("print('test')")
            temp_path = f.name

        try:
            validator = create_validator()
            result = validator.validate_file(temp_path)

            assert result.is_valid
            assert result.file_path is not None
            assert result.file_type == ".py"
        finally:
            Path(temp_path).unlink()

    def test_validate_unsupported_extension(self):
        """Test validation of unsupported file type."""
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".xyz",
            delete=False,
            encoding="utf-8"
        ) as f:
            f.write("test content")
            temp_path = f.name

        try:
            validator = create_validator()
            result = validator.validate_file(temp_path)

            assert not result.is_valid
            assert any("unsupported" in e.lower() for e in result.errors)
        finally:
            Path(temp_path).unlink()


class TestFileHandler:
    """Tests for the FileHandler class."""

    def test_read_file(self):
        """Test reading a file."""
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False,
            encoding="utf-8"
        ) as f:
            f.write("test content\nline 2")
            temp_path = f.name

        try:
            handler = create_file_handler()
            content = handler.read_file(Path(temp_path))

            assert content.content == "test content\nline 2"
            assert content.size_bytes > 0
        finally:
            Path(temp_path).unlink()

    def test_write_file(self):
        """Test writing a file."""
        handler = create_file_handler()
        temp_dir = tempfile.mkdtemp()
        output_path = Path(temp_dir) / "output.py"

        try:
            handler.write_file(output_path, "new content")

            assert output_path.exists()
            assert output_path.read_text() == "new content"
        finally:
            output_path.unlink()
            Path(temp_dir).rmdir()

    def test_generate_output_path(self):
        """Test output path generation."""
        handler = create_file_handler()
        input_path = Path("/some/path/input.py")

        output_path = handler.generate_output_path(input_path)

        assert output_path.stem == "input_refactored"
        assert output_path.suffix == ".py"


class TestPromptBuilder:
    """Tests for the PromptBuilder class."""

    def test_build_refactor_prompt(self):
        """Test building a refactor prompt."""
        builder = create_prompt_builder("python")
        prompt = builder.build_refactor_prompt("def test(): pass")

        assert prompt.system_instruction is not None
        assert "refactor" in prompt.user_prompt.lower()
        assert "def test(): pass" in prompt.user_prompt

    def test_build_change_report(self):
        """Test building a change report."""
        report = PromptBuilder.build_change_report(
            file_path="test.py",
            language="python",
            original_size=100,
            refactored_size=200,
            issues=["Issue 1", "Issue 2"],
            changes=["Change 1"],
            solid_principles=["Single Responsibility"]
        )

        assert "test.py" in report
        assert "Issue 1" in report
        assert "Change 1" in report
        assert "Single Responsibility" in report


class TestValidatorIntegration:
    """Integration tests for validator."""

    def test_validator_with_empty_file(self):
        """Test validator handles empty file."""
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False
        ) as f:
            temp_path = f.name

        try:
            validator = create_validator()
            result = validator.validate_file(temp_path)

            assert not result.is_valid
            assert "empty" in result.errors[0].lower()
        finally:
            Path(temp_path).unlink()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

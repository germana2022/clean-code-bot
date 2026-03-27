"""Refactor service module - orchestrates the code refactoring process.

This module coordinates between security, validation, prompt building,
LLM client, and output writing to provide a complete refactoring pipeline.
"""

import re
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

from .security import SecurityManager, create_security_manager
from .validator import InputValidator, create_validator
from .file_handler import FileHandler, create_file_handler
from .prompt_builder import PromptBuilder, create_prompt_builder
from .llm_client import LLMClientBase, create_llm_client
from .config import ConfigManager, LLMConfig


@dataclass
class RefactorResult:
    """Result of a refactoring operation."""
    success: bool
    original_content: str
    refactored_content: str
    report: Optional[str]
    warnings: list[str]
    errors: list[str]


class RefactorService:
    """Main service for code refactoring operations."""

    def __init__(
        self,
        config: ConfigManager,
        security_manager: Optional[SecurityManager] = None,
        validator: Optional[InputValidator] = None,
        file_handler: Optional[FileHandler] = None,
        llm_client: Optional[LLMClientBase] = None
    ) -> None:
        self.config = config
        self.app_config = config.get_app_config()
        self.security_manager = security_manager or create_security_manager()
        self.validator = validator or create_validator(
            max_size_kb=self.app_config.max_file_size_kb
        )
        self.file_handler = file_handler or create_file_handler()
        self.llm_client = llm_client

    def refactor_file(
        self,
        input_path: str,
        output_path: Optional[str] = None,
        generate_report: bool = True,
        language: Optional[str] = None
    ) -> RefactorResult:
        """Refactor a code file.

        Args:
            input_path: Path to the input file.
            output_path: Optional path for the output file.
            generate_report: Whether to generate a change report.
            language: Programming language (auto-detected if not specified).

        Returns:
            RefactorResult with refactored code and any reports.
        """
        warnings = []
        errors = []

        validation = self.validator.validate_file(input_path)
        if not validation.is_valid:
            return RefactorResult(
                success=False,
                original_content="",
                refactored_content="",
                report=None,
                warnings=validation.warnings,
                errors=validation.errors
            )

        warnings.extend(validation.warnings)

        if validation.file_path is None:
            return RefactorResult(
                success=False,
                original_content="",
                refactored_content="",
                report=None,
                warnings=warnings,
                errors=["File path is None after validation"]
            )

        file_content = self.file_handler.read_file(validation.file_path)

        detected_language = language or self._detect_language(
            validation.file_type or ".py"
        )

        security_result = self.security_manager.validate_and_sanitize(
            file_content.content,
            max_size_kb=self.app_config.max_file_size_kb
        )

        if not security_result.is_safe:
            return RefactorResult(
                success=False,
                original_content=file_content.content,
                refactored_content="",
                report=None,
                warnings=warnings,
                errors=security_result.errors
            )

        warnings.extend(security_result.warnings)

        if self.llm_client is None:
            llm_config = self.config.get_llm_config()
            self.llm_client = create_llm_client(
                provider=llm_config.provider,
                api_key=llm_config.api_key,
                model=llm_config.model,
                temperature=llm_config.temperature,
                max_tokens=llm_config.max_tokens
            )

        prompt_builder = create_prompt_builder(detected_language)
        prompt = prompt_builder.build_full_refactor_prompt(
            security_result.sanitized_content,
            include_analysis=generate_report
        )

        response = self.llm_client.generate(
            prompt.system_instruction,
            prompt.user_prompt
        )

        refactored_content = self._extract_code_from_response(
            response.content,
            detected_language
        )

        if not refactored_content.strip():
            errors.append("Failed to extract refactored code from LLM response")
            return RefactorResult(
                success=False,
                original_content=file_content.content,
                refactored_content="",
                report=None,
                warnings=warnings,
                errors=errors
            )

        report = None
        if generate_report:
            issues = self._extract_issues_from_response(response.content)
            changes = self._extract_changes_from_response(response.content)
            solid_principles = self._extract_solid_principles(response.content)

            report = PromptBuilder.build_change_report(
                file_path=str(validation.file_path),
                language=detected_language,
                original_size=len(file_content.content),
                refactored_size=len(refactored_content),
                issues=issues,
                changes=changes,
                solid_principles=solid_principles
            )

        output_file_path = None
        if output_path:
            output_validation = self.validator.validate_output_path(output_path)
            if not output_validation.is_valid:
                errors.extend(output_validation.errors)
            else:
                output_file_path = output_validation.file_path
        elif validation.file_path:
            output_file_path = self.file_handler.generate_output_path(
                validation.file_path
            )

        if output_file_path:
            self.file_handler.write_file(
                output_file_path,
                refactored_content,
                create_backup=False
            )

        return RefactorResult(
            success=True,
            original_content=file_content.content,
            refactored_content=refactored_content,
            report=report,
            warnings=warnings,
            errors=errors
        )

    def _detect_language(self, file_extension: str) -> str:
        """Detect programming language from file extension.

        Args:
            file_extension: File extension (e.g., ".py", ".js").

        Returns:
            Language name.
        """
        language_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".jsx": "javascript",
            ".tsx": "typescript",
        }
        return language_map.get(file_extension.lower(), "python")

    def _extract_code_from_response(self, response: str, language: str) -> str:
        """Extract code from markdown code block in response.

        Args:
            response: LLM response text.
            language: Programming language.

        Returns:
            Extracted code content.
        """
        pattern = rf"```{language}\s*(.*?)```"
        match = re.search(pattern, response, re.DOTALL)

        if match:
            return match.group(1).strip()

        pattern = r"```\s*(.*?)```"
        match = re.search(pattern, response, re.DOTALL)
        if match:
            code = match.group(1).strip()
            lines = code.split("\n")
            if lines and lines[0].strip() not in ["python", "javascript", "typescript"]:
                return code
            return "\n".join(lines[1:]) if len(lines) > 1 else code

        return response.strip()

    def _extract_issues_from_response(self, response: str) -> list[str]:
        """Extract identified issues from response.

        Args:
            response: LLM response text.

        Returns:
            List of issues.
        """
        issues = []
        patterns = [
            r"(?:Issues?|Problems?|Code smells)[:\s]+(.*?)(?:\n\n|\n##|\Z)",
            r"-\s*(?:Issue|Problem)[:\s]+(.*)",
        ]

        for pattern in patterns:
            matches = re.findall(pattern, response, re.IGNORECASE | re.DOTALL)
            issues.extend([m.strip() for m in matches if m.strip()])

        return issues[:10]

    def _extract_changes_from_response(self, response: str) -> list[str]:
        """Extract changes made from response.

        Args:
            response: LLM response text.

        Returns:
            List of changes.
        """
        changes = []
        patterns = [
            r"(?:Changes|Modifications)[:\s]+(.*?)(?:\n\n|\n##|\Z)",
            r"-\s*(?:Change|Modification)[:\s]+(.*)",
        ]

        for pattern in patterns:
            matches = re.findall(pattern, response, re.IGNORECASE | re.DOTALL)
            changes.extend([m.strip() for m in matches if m.strip()])

        return changes[:10]

    def _extract_solid_principles(self, response: str) -> list[str]:
        """Extract SOLID principles applied from response.

        Args:
            response: LLM response text.

        Returns:
            List of SOLID principles.
        """
        principles = []
        solid_names = [
            "Single Responsibility",
            "Open/Closed",
            "Liskov Substitution",
            "Interface Segregation",
            "Dependency Inversion"
        ]

        for principle in solid_names:
            if principle.lower() in response.lower():
                principles.append(principle)

        return principles


def create_refactor_service(config: ConfigManager) -> RefactorService:
    """Factory function to create a RefactorService.

    Args:
        config: Configuration manager.

    Returns:
        A new RefactorService instance.
    """
    return RefactorService(config=config)

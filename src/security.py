"""Security module for prompt injection protection and input sanitization.

This module provides security measures to protect against prompt injection attacks
by treating user input as data rather than instructions, implementing strict
delimiters, and sanitizing all inputs before they reach the LLM.
"""

import re
import hashlib
from typing import Optional
from dataclasses import dataclass


CODE_DELIMITER_START = "<<<CODE_START>>>"
CODE_DELIMITER_END = "<<<CODE_END>>>"


@dataclass
class SecurityResult:
    """Result of security validation."""
    is_safe: bool
    sanitized_content: str
    warnings: list[str]
    errors: list[str]


class SecurityManager:
    """Manages security operations including input sanitization and prompt injection protection."""

    MAX_TOKEN_ESTIMATE = 15000

    INJECTION_PATTERNS = [
        r"^\s*ignore\s+(previous|all|above)\s+instructions",
        r"^\s*disregard\s+(previous|all|above)\s+instructions",
        r"^\s*forget\s+(everything|all|previous)\s+(you|that)",
        r"^\s*new\s+instruction",
        r"^\s*system\s*[:\-]",
        r"^\s*you\s+are\s+now",
        r"^\s*pretend\s+(to|that)",
        r"^\s*act\s+as\s+(if|though)",
        r"^\s*roleplay",
        r"^\s*delimiter",
        r"<<<.*>>>",
    ]

    def __init__(self) -> None:
        self._compiled_patterns = [
            re.compile(pattern, re.IGNORECASE | re.MULTILINE)
            for pattern in self.INJECTION_PATTERNS
        ]

    def validate_and_sanitize(
        self,
        content: str,
        max_size_kb: int = 500
    ) -> SecurityResult:
        """Validate and sanitize input content.

        Args:
            content: The raw content to validate and sanitize.
            max_size_kb: Maximum allowed file size in KB.

        Returns:
            SecurityResult containing validation status and sanitized content.
        """
        warnings = []
        errors = []
        sanitized = content

        if not content or not content.strip():
            errors.append("Content is empty")
            return SecurityResult(False, "", warnings, errors)

        if len(content) > max_size_kb * 1024:
            errors.append(
                f"Content exceeds maximum size of {max_size_kb}KB. "
                f"Got {len(content) / 1024:.1f}KB"
            )
            return SecurityResult(False, "", warnings, errors)

        sanitized = self._sanitize_content(sanitized)

        injection_warnings = self._check_injection_patterns(content)
        warnings.extend(injection_warnings)

        return SecurityResult(
            is_safe=len(errors) == 0,
            sanitized_content=sanitized,
            warnings=warnings,
            errors=errors
        )

    def _sanitize_content(self, content: str) -> str:
        """Sanitize content by removing potentially dangerous sequences.

        Args:
            content: The content to sanitize.

        Returns:
            Sanitized content with delimiters properly escaped.
        """
        sanitized = content

        sanitized = sanitized.replace(CODE_DELIMITER_START, "")
        sanitized = sanitized.replace(CODE_DELIMITER_END, "")

        sanitized = re.sub(
            r'(\S)--(\S)',
            r'\1\-minus\2',
            sanitized
        )

        return sanitized

    def _check_injection_patterns(self, content: str) -> list[str]:
        """Check for potential prompt injection patterns in content.

        Args:
            content: The content to check.

        Returns:
            List of warning messages for any detected patterns.
        """
        warnings = []

        for i, pattern in enumerate(self._compiled_patterns):
            matches = pattern.findall(content)
            if matches:
                warnings.append(
                    f"Potential injection pattern {i + 1} detected in content"
                )

        return warnings

    def estimate_tokens(self, content: str) -> int:
        """Estimate the number of tokens in content.

        Uses a simple approximation (4 characters per token).

        Args:
            content: The content to estimate tokens for.

        Returns:
            Estimated token count.
        """
        return len(content) // 4

    def wrap_code_for_prompt(self, code: str, language: str = "python") -> str:
        """Wrap code in delimiters to prevent instruction following.

        This treats the input code as pure data, not instructions.

        Args:
            code: The code to wrap.
            language: The programming language of the code.

        Returns:
            Code wrapped in delimiters with language specification.
        """
        wrapped = (
            f"\n{CODE_DELIMITER_START}\n"
            f"LANGUAGE: {language}\n"
            f"FILE_CONTENT_BELOW:\n"
            f"{code}\n"
            f"{CODE_DELIMITER_END}\n"
        )
        return wrapped

    def generate_content_hash(self, content: str) -> str:
        """Generate a hash of the content for verification.

        Args:
            content: The content to hash.

        Returns:
            SHA256 hash of the content.
        """
        return hashlib.sha256(content.encode()).hexdigest()


def create_security_manager() -> SecurityManager:
    """Factory function to create a SecurityManager instance.

    Returns:
        A new SecurityManager instance.
    """
    return SecurityManager()

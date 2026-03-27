"""Clean Code Bot - Automated Refactoring Tool

A CLI tool that refactors poorly structured code into clean,
documented, and SOLID-compliant code using LLM APIs.
"""

__version__ = "1.0.0"
__author__ = "Clean Code Bot Team"

from .cli import main
from .config import ConfigManager, get_config_manager
from .refactor_service import RefactorService, create_refactor_service
from .security import SecurityManager, create_security_manager
from .validator import InputValidator, create_validator
from .file_handler import FileHandler, create_file_handler
from .prompt_builder import PromptBuilder, create_prompt_builder
from .llm_client import LLMClientBase, create_llm_client
from .output_writer import OutputWriter, create_output_writer

__all__ = [
    "main",
    "ConfigManager",
    "get_config_manager",
    "RefactorService",
    "create_refactor_service",
    "SecurityManager",
    "create_security_manager",
    "InputValidator",
    "create_validator",
    "FileHandler",
    "create_file_handler",
    "PromptBuilder",
    "create_prompt_builder",
    "LLMClientBase",
    "create_llm_client",
    "OutputWriter",
    "create_output_writer",
]

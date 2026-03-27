"""Configuration management module.

This module handles loading and accessing configuration from environment
variables, providing a centralized configuration interface.
"""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class LLMConfig:
    """Configuration for LLM provider."""
    provider: str
    api_key: str
    model: str
    temperature: float = 0.2
    max_tokens: int = 4000


@dataclass
class AppConfig:
    """Main application configuration."""
    llm: LLMConfig
    max_file_size_kb: int
    default_output_dir: Optional[Path]
    enable_verbose: bool


class ConfigManager:
    """Manages application configuration from environment variables."""

    ENV_FILE = ".env"

    DEFAULT_MAX_FILE_SIZE_KB = 500
    DEFAULT_TEMPERATURE = 0.2
    DEFAULT_MAX_TOKENS = 4000
    DEFAULT_MODEL_OPENAI = "gpt-4o-mini"
    DEFAULT_MODEL_GROQ = "llama-3.1-8b-instant"

    def __init__(self, env_file: Optional[Path] = None) -> None:
        self._load_environment(env_file)

    def _load_environment(self, env_file: Optional[Path]) -> None:
        """Load environment variables from .env file if it exists."""
        if env_file and env_file.exists():
            load_dotenv(env_file)
        else:
            default_env = Path(self.ENV_FILE)
            if default_env.exists():
                load_dotenv(default_env)

    def get_llm_config(self) -> LLMConfig:
        """Get LLM configuration from environment.

        Returns:
            LLMConfig with provider settings.

        Raises:
            ValueError: If required configuration is missing.
        """
        provider = os.getenv("LLM_PROVIDER", "openai").lower()

        if provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY", "")
            model = os.getenv("OPENAI_MODEL", self.DEFAULT_MODEL_OPENAI)
        elif provider == "groq":
            api_key = os.getenv("GROQ_API_KEY", "")
            model = os.getenv("GROQ_MODEL", self.DEFAULT_MODEL_GROQ)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

        if not api_key:
            raise ValueError(
                f"API key not found for provider '{provider}'. "
                f"Please set {'OPENAI_API_KEY' if provider == 'openai' else 'GROQ_API_KEY'} "
                "in environment or .env file."
            )

        try:
            temperature = float(os.getenv("LLM_TEMPERATURE", str(self.DEFAULT_TEMPERATURE)))
        except ValueError:
            temperature = self.DEFAULT_TEMPERATURE

        try:
            max_tokens = int(os.getenv("LLM_MAX_TOKENS", str(self.DEFAULT_MAX_TOKENS)))
        except ValueError:
            max_tokens = self.DEFAULT_MAX_TOKENS

        return LLMConfig(
            provider=provider,
            api_key=api_key,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )

    def get_app_config(self) -> AppConfig:
        """Get application configuration from environment.

        Returns:
            AppConfig with application settings.
        """
        try:
            max_file_size_kb = int(os.getenv("MAX_FILE_SIZE_KB", str(self.DEFAULT_MAX_FILE_SIZE_KB)))
        except ValueError:
            max_file_size_kb = self.DEFAULT_MAX_FILE_SIZE_KB

        output_dir = os.getenv("DEFAULT_OUTPUT_DIR")
        default_output_dir = Path(output_dir) if output_dir else None

        enable_verbose = os.getenv("ENABLE_VERBOSE", "false").lower() == "true"

        return AppConfig(
            llm=self.get_llm_config(),
            max_file_size_kb=max_file_size_kb,
            default_output_dir=default_output_dir,
            enable_verbose=enable_verbose
        )


_config_manager: Optional[ConfigManager] = None


def get_config_manager(env_file: Optional[Path] = None) -> ConfigManager:
    """Get or create the global ConfigManager instance.

    Args:
        env_file: Optional path to .env file.

    Returns:
        ConfigManager instance.
    """
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager(env_file)
    return _config_manager


def reset_config_manager() -> None:
    """Reset the global ConfigManager instance."""
    global _config_manager
    _config_manager = None

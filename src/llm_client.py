"""LLM client module for interfacing with OpenAI and Groq APIs.

This module provides a unified interface for different LLM providers
with proper error handling and retry logic.
"""

import time
from abc import ABC, abstractmethod
from typing import Optional
from dataclasses import dataclass
import openai


@dataclass
class LLMResponse:
    """Represents a response from an LLM."""
    content: str
    model: str
    provider: str
    tokens_used: Optional[int] = None


class LLMClientBase(ABC):
    """Abstract base class for LLM clients."""

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        """Generate a response from the LLM.

        Args:
            system_prompt: System instruction prompt.
            user_prompt: User prompt with the task.

        Returns:
            LLMResponse with the generated content.
        """
        pass


class OpenAIClient(LLMClientBase):
    """Client for OpenAI API."""

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o-mini",
        temperature: float = 0.2,
        max_tokens: int = 4000,
        max_retries: int = 3
    ) -> None:
        self.client = openai.OpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.max_retries = max_retries

    def generate(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        """Generate a response using OpenAI API.

        Args:
            system_prompt: System instruction prompt.
            user_prompt: User prompt with the task.

        Returns:
            LLMResponse with the generated content.

        Raises:
            openai.APIError: If API call fails after retries.
        """
        last_error = None

        for attempt in range(self.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )

                content = response.choices[0].message.content
                if content is None:
                    raise ValueError("Empty response from OpenAI")

                return LLMResponse(
                    content=content,
                    model=self.model,
                    provider="openai",
                    tokens_used=response.usage.total_tokens if response.usage else None
                )

            except openai.APIError as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                    continue
                raise

            except Exception as e:
                raise ValueError(f"Unexpected error calling OpenAI: {e}") from e

        raise ValueError(f"Failed after {self.max_retries} retries: {last_error}")


class GroqClient(LLMClientBase):
    """Client for Groq Cloud API (compatible with OpenAI interface)."""

    def __init__(
        self,
        api_key: str,
        model: str = "llama-3.1-8b-instant",
        temperature: float = 0.2,
        max_tokens: int = 4000,
        max_retries: int = 3
    ) -> None:
        self.client = openai.OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.max_retries = max_retries

    def generate(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        """Generate a response using Groq API.

        Args:
            system_prompt: System instruction prompt.
            user_prompt: User prompt with the task.

        Returns:
            LLMResponse with the generated content.

        Raises:
            openai.APIError: If API call fails after retries.
        """
        last_error = None

        for attempt in range(self.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )

                content = response.choices[0].message.content
                if content is None:
                    raise ValueError("Empty response from Groq")

                return LLMResponse(
                    content=content,
                    model=self.model,
                    provider="groq",
                    tokens_used=response.usage.total_tokens if response.usage else None
                )

            except openai.APIError as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                    continue
                raise

            except Exception as e:
                raise ValueError(f"Unexpected error calling Groq: {e}") from e

        raise ValueError(f"Failed after {self.max_retries} retries: {last_error}")


def create_llm_client(
    provider: str,
    api_key: str,
    model: str,
    temperature: float = 0.2,
    max_tokens: int = 4000
) -> LLMClientBase:
    """Factory function to create an LLM client.

    Args:
        provider: Provider name ("openai" or "groq").
        api_key: API key for the provider.
        model: Model name to use.
        temperature: Sampling temperature.
        max_tokens: Maximum tokens to generate.

    Returns:
        An LLM client instance.

    Raises:
        ValueError: If provider is not supported.
    """
    provider = provider.lower()

    if provider == "openai":
        return OpenAIClient(
            api_key=api_key,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )
    elif provider == "groq":
        return GroqClient(
            api_key=api_key,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")

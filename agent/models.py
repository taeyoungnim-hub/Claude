"""Multi-model router supporting OpenAI GPT and Anthropic Claude."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

import anthropic
import openai

from agent.config import ModelConfig


class Provider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


# Model name -> Provider mapping
MODEL_PROVIDERS: dict[str, Provider] = {
    "gpt-4o": Provider.OPENAI,
    "gpt-4o-mini": Provider.OPENAI,
    "gpt-4-turbo": Provider.OPENAI,
    "o1": Provider.OPENAI,
    "o1-mini": Provider.OPENAI,
    "claude-opus-4-6": Provider.ANTHROPIC,
    "claude-sonnet-4-5-20250929": Provider.ANTHROPIC,
    "claude-haiku-4-5-20251001": Provider.ANTHROPIC,
}

# Task type -> recommended model mapping
TASK_MODEL_MAP: dict[str, str] = {
    "summarize": "gpt-4o-mini",  # Fast, cost-effective for summaries
    "analyze": "gpt-4o",  # Strong analytical reasoning
    "research": "claude-sonnet-4-5-20250929",  # Long-context, nuanced research
    "report": "claude-sonnet-4-5-20250929",  # Structured writing
    "extract": "gpt-4o-mini",  # Data extraction
    "compare": "gpt-4o",  # Comparative analysis
    "trend": "gpt-4o",  # Trend analysis
    "general": "gpt-4o",  # Default
}


@dataclass
class ModelResponse:
    """Standardized response from any model."""

    content: str
    model: str
    provider: Provider
    usage: dict[str, int]


class ModelRouter:
    """Routes requests to the appropriate AI model based on task type."""

    def __init__(self, config: ModelConfig):
        self.config = config
        self._openai_client: openai.OpenAI | None = None
        self._anthropic_client: anthropic.Anthropic | None = None

    @property
    def openai_client(self) -> openai.OpenAI:
        if self._openai_client is None:
            self._openai_client = openai.OpenAI(api_key=self.config.openai_api_key)
        return self._openai_client

    @property
    def anthropic_client(self) -> anthropic.Anthropic:
        if self._anthropic_client is None:
            self._anthropic_client = anthropic.Anthropic(
                api_key=self.config.anthropic_api_key
            )
        return self._anthropic_client

    def select_model(self, task_type: str) -> str:
        """Select the best model for a given task type."""
        return TASK_MODEL_MAP.get(task_type, self.config.default_model)

    def _get_provider(self, model: str) -> Provider:
        """Determine provider from model name."""
        if model in MODEL_PROVIDERS:
            return MODEL_PROVIDERS[model]
        if model.startswith("gpt") or model.startswith("o1"):
            return Provider.OPENAI
        if model.startswith("claude"):
            return Provider.ANTHROPIC
        return Provider.OPENAI

    def chat(
        self,
        messages: list[dict[str, str]],
        task_type: str = "general",
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> ModelResponse:
        """Send a chat request to the appropriate model.

        Args:
            messages: List of message dicts with 'role' and 'content'.
            task_type: Type of task for automatic model selection.
            model: Override model selection. If None, auto-selects based on task_type.
            temperature: Sampling temperature.
            max_tokens: Maximum response tokens.

        Returns:
            ModelResponse with the model's reply.
        """
        selected_model = model or self.select_model(task_type)
        provider = self._get_provider(selected_model)

        try:
            if provider == Provider.OPENAI:
                return self._call_openai(
                    messages, selected_model, temperature, max_tokens
                )
            else:
                return self._call_anthropic(
                    messages, selected_model, temperature, max_tokens
                )
        except (openai.APIError, anthropic.APIError):
            # Fallback to the other provider
            fallback_model = (
                self.config.fallback_model
                if provider == Provider.OPENAI
                else self.config.default_model
            )
            fallback_provider = self._get_provider(fallback_model)
            if fallback_provider == Provider.OPENAI:
                return self._call_openai(
                    messages, fallback_model, temperature, max_tokens
                )
            else:
                return self._call_anthropic(
                    messages, fallback_model, temperature, max_tokens
                )

    def _call_openai(
        self,
        messages: list[dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> ModelResponse:
        """Call OpenAI API."""
        response = self.openai_client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        choice = response.choices[0]
        return ModelResponse(
            content=choice.message.content or "",
            model=model,
            provider=Provider.OPENAI,
            usage={
                "input_tokens": response.usage.prompt_tokens if response.usage else 0,
                "output_tokens": (
                    response.usage.completion_tokens if response.usage else 0
                ),
            },
        )

    def _call_anthropic(
        self,
        messages: list[dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> ModelResponse:
        """Call Anthropic API."""
        system_msg = ""
        chat_messages = []
        for msg in messages:
            if msg["role"] == "system":
                system_msg = msg["content"]
            else:
                chat_messages.append(msg)

        kwargs: dict = {
            "model": model,
            "messages": chat_messages,
            "max_tokens": max_tokens,
        }
        if system_msg:
            kwargs["system"] = system_msg
        if temperature > 0:
            kwargs["temperature"] = temperature

        response = self.anthropic_client.messages.create(**kwargs)
        return ModelResponse(
            content=response.content[0].text if response.content else "",
            model=model,
            provider=Provider.ANTHROPIC,
            usage={
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            },
        )

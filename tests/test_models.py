"""Tests for the multi-model router."""

from unittest.mock import MagicMock, patch

from agent.config import ModelConfig
from agent.models import ModelRouter, Provider


class TestModelRouter:
    def setup_method(self):
        self.config = ModelConfig(
            openai_api_key="test-openai-key",
            anthropic_api_key="test-anthropic-key",
        )
        self.router = ModelRouter(self.config)

    def test_select_model_for_summarize(self):
        assert self.router.select_model("summarize") == "gpt-4o-mini"

    def test_select_model_for_research(self):
        assert self.router.select_model("research") == "claude-sonnet-4-5-20250929"

    def test_select_model_for_report(self):
        assert self.router.select_model("report") == "claude-sonnet-4-5-20250929"

    def test_select_model_for_unknown_falls_back_to_default(self):
        result = self.router.select_model("unknown_task")
        assert result == self.config.default_model

    def test_get_provider_openai(self):
        assert self.router._get_provider("gpt-4o") == Provider.OPENAI
        assert self.router._get_provider("gpt-4o-mini") == Provider.OPENAI

    def test_get_provider_anthropic(self):
        assert self.router._get_provider("claude-sonnet-4-5-20250929") == Provider.ANTHROPIC
        assert self.router._get_provider("claude-opus-4-6") == Provider.ANTHROPIC

    def test_get_provider_unknown_defaults_to_openai(self):
        assert self.router._get_provider("unknown-model") == Provider.OPENAI

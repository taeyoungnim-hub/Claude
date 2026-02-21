"""Tests for agent configuration."""

import os
from pathlib import Path
from unittest.mock import patch

from agent.config import AgentConfig, ModelConfig, SearchConfig


class TestModelConfig:
    def test_defaults(self):
        with patch.dict(os.environ, {}, clear=True):
            config = ModelConfig(
                openai_api_key="test-key", anthropic_api_key="test-key"
            )
            assert config.default_model == "gpt-4o"
            assert config.fallback_model == "claude-sonnet-4-5-20250929"

    def test_env_override(self):
        with patch.dict(os.environ, {"DEFAULT_MODEL": "gpt-4o-mini"}):
            config = ModelConfig(openai_api_key="k", anthropic_api_key="k")
            assert config.default_model == "gpt-4o-mini"


class TestSearchConfig:
    def test_defaults(self):
        with patch.dict(os.environ, {}, clear=True):
            config = SearchConfig()
            assert config.max_results == 10
            assert config.timeout == 30

    def test_env_override(self):
        with patch.dict(os.environ, {"SEARCH_MAX_RESULTS": "5"}):
            config = SearchConfig()
            assert config.max_results == 5


class TestAgentConfig:
    def test_report_dir_created(self, tmp_path):
        with patch.dict(os.environ, {"REPORT_OUTPUT_DIR": str(tmp_path / "out")}):
            config = AgentConfig()
            assert config.report_output_dir.exists()

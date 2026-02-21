"""Configuration management for the research agent."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass
class ModelConfig:
    """Configuration for AI models."""

    openai_api_key: str = ""
    anthropic_api_key: str = ""
    default_model: str = "gpt-4o"
    fallback_model: str = "claude-sonnet-4-5-20250929"

    def __post_init__(self):
        self.openai_api_key = self.openai_api_key or os.getenv("OPENAI_API_KEY", "")
        self.anthropic_api_key = self.anthropic_api_key or os.getenv(
            "ANTHROPIC_API_KEY", ""
        )
        self.default_model = os.getenv("DEFAULT_MODEL", self.default_model)
        self.fallback_model = os.getenv("FALLBACK_MODEL", self.fallback_model)


@dataclass
class SearchConfig:
    """Configuration for web search."""

    max_results: int = 10
    timeout: int = 30

    def __post_init__(self):
        self.max_results = int(os.getenv("SEARCH_MAX_RESULTS", self.max_results))
        self.timeout = int(os.getenv("SEARCH_TIMEOUT", self.timeout))


@dataclass
class AgentConfig:
    """Top-level agent configuration."""

    model: ModelConfig = field(default_factory=ModelConfig)
    search: SearchConfig = field(default_factory=SearchConfig)
    report_output_dir: Path = Path("./reports")

    def __post_init__(self):
        self.report_output_dir = Path(
            os.getenv("REPORT_OUTPUT_DIR", str(self.report_output_dir))
        )
        self.report_output_dir.mkdir(parents=True, exist_ok=True)

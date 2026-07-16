"""Unit tests for src.config — configuration loading."""

import os
from unittest.mock import patch

from src.config import Config


class TestConfig:
    def test_default_values(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("LLM_PROVIDER", None)
            os.environ.pop("LLM_MODEL", None)
            os.environ.pop("LLM_API_KEY", None)
            cfg = Config()
            assert cfg.llm_provider in ("openai", "google_genai", "anthropic")
            assert cfg.embedding_provider in ("local", "openai", "google_genai")

    def test_env_override(self):
        with patch.dict(os.environ, {"LLM_PROVIDER": "anthropic", "LLM_MODEL": "claude-3"}):
            cfg = Config()
            assert cfg.llm_provider == "anthropic"
            assert cfg.llm_model == "claude-3"

    def test_vector_store_path_default(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("VECTOR_STORE_PATH", None)
            cfg = Config()
            assert cfg.vector_store_path == "./.chroma"

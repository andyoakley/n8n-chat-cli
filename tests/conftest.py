"""Pytest configuration and shared fixtures."""

import pytest
import os
from unittest.mock import patch


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    """Automatically clean environment variables and prevent .env loading before each test."""
    # Mock load_dotenv to prevent it from loading the .env file
    with patch('n8n_cli_chat.config.load_dotenv'):
        env_vars = [
            "N8N_WEBHOOK_URL",
            "N8N_AUTH_USERNAME",
            "N8N_AUTH_PASSWORD",
            "N8N_MESSAGE_FIELD",
            "N8N_RESPONSE_FIELD",
            "N8N_TIMEOUT",
            "N8N_MAX_MESSAGE_LENGTH",
        ]
        for var in env_vars:
            monkeypatch.delenv(var, raising=False)

        yield

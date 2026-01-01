"""Tests for the configuration module."""

import os
import pytest
from unittest.mock import patch

from n8n_cli_chat.config import Config, load_config


class TestConfig:
    """Test suite for Config class."""

    def test_init_with_required_env(self, monkeypatch):
        """Test initialization with required environment variables."""
        monkeypatch.setenv("N8N_WEBHOOK_URL", "https://example.com/webhook")

        config = Config()

        assert config.webhook_url == "https://example.com/webhook"
        assert config.auth_username is None
        assert config.auth_password is None
        assert config.message_field == "message"
        assert config.response_field == "response"
        assert config.timeout == 30
        assert config.max_message_length == 10000

    def test_init_with_custom_env_values(self, monkeypatch):
        """Test initialization with custom environment variables."""
        monkeypatch.setenv("N8N_WEBHOOK_URL", "https://example.com/webhook")
        monkeypatch.setenv("N8N_MESSAGE_FIELD", "input")
        monkeypatch.setenv("N8N_RESPONSE_FIELD", "output")
        monkeypatch.setenv("N8N_TIMEOUT", "60")
        monkeypatch.setenv("N8N_MAX_MESSAGE_LENGTH", "5000")

        config = Config()

        assert config.webhook_url == "https://example.com/webhook"
        assert config.message_field == "input"
        assert config.response_field == "output"
        assert config.timeout == 60
        assert config.max_message_length == 5000

    def test_init_with_auth_credentials(self, monkeypatch):
        """Test initialization with authentication credentials."""
        monkeypatch.setenv("N8N_WEBHOOK_URL", "https://example.com/webhook")
        monkeypatch.setenv("N8N_AUTH_USERNAME", "testuser")
        monkeypatch.setenv("N8N_AUTH_PASSWORD", "testpass")

        config = Config()

        assert config.auth_username == "testuser"
        assert config.auth_password == "testpass"

    def test_init_without_webhook_url(self, monkeypatch):
        """Test initialization without webhook URL."""
        monkeypatch.delenv("N8N_WEBHOOK_URL", raising=False)

        config = Config()

        assert config.webhook_url is None

    def test_validate_success(self, monkeypatch):
        """Test successful validation."""
        monkeypatch.setenv("N8N_WEBHOOK_URL", "https://example.com/webhook")

        config = Config()
        config.validate()

    def test_validate_missing_webhook_url(self, monkeypatch):
        """Test validation fails when webhook URL is missing."""
        monkeypatch.delenv("N8N_WEBHOOK_URL", raising=False)

        config = Config()

        with pytest.raises(SystemExit) as exc_info:
            config.validate()

        assert exc_info.value.code == 1

    def test_validate_invalid_url_no_protocol(self, monkeypatch):
        """Test validation fails with invalid URL (no protocol)."""
        monkeypatch.setenv("N8N_WEBHOOK_URL", "example.com/webhook")

        config = Config()

        with pytest.raises(SystemExit) as exc_info:
            config.validate()

        assert exc_info.value.code == 1

    def test_validate_http_url(self, monkeypatch):
        """Test validation succeeds with HTTP URL."""
        monkeypatch.setenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook")

        config = Config()
        config.validate()

    def test_validate_https_url(self, monkeypatch):
        """Test validation succeeds with HTTPS URL."""
        monkeypatch.setenv("N8N_WEBHOOK_URL", "https://example.com/webhook")

        config = Config()
        config.validate()

    def test_load_config_success(self, monkeypatch):
        """Test load_config function with valid configuration."""
        monkeypatch.setenv("N8N_WEBHOOK_URL", "https://example.com/webhook")

        config = load_config()

        assert isinstance(config, Config)
        assert config.webhook_url == "https://example.com/webhook"

    def test_load_config_failure(self, monkeypatch):
        """Test load_config function with missing configuration."""
        monkeypatch.delenv("N8N_WEBHOOK_URL", raising=False)

        with pytest.raises(SystemExit):
            load_config()

    def test_timeout_conversion_to_int(self, monkeypatch):
        """Test timeout is properly converted to integer."""
        monkeypatch.setenv("N8N_WEBHOOK_URL", "https://example.com/webhook")
        monkeypatch.setenv("N8N_TIMEOUT", "45")

        config = Config()

        assert isinstance(config.timeout, int)
        assert config.timeout == 45

    def test_max_message_length_conversion_to_int(self, monkeypatch):
        """Test max_message_length is properly converted to integer."""
        monkeypatch.setenv("N8N_WEBHOOK_URL", "https://example.com/webhook")
        monkeypatch.setenv("N8N_MAX_MESSAGE_LENGTH", "20000")

        config = Config()

        assert isinstance(config.max_message_length, int)
        assert config.max_message_length == 20000

    def test_dotenv_file_loading(self, tmp_path, monkeypatch):
        """Test that .env file is loaded if present."""
        from unittest.mock import patch
        from dotenv import load_dotenv as real_load_dotenv

        env_file = tmp_path / ".env"
        env_file.write_text("N8N_WEBHOOK_URL=https://from-dotenv.com/webhook\n")

        monkeypatch.chdir(tmp_path)
        monkeypatch.delenv("N8N_WEBHOOK_URL", raising=False)

        # Temporarily unpatch load_dotenv for this test
        with patch('n8n_cli_chat.config.load_dotenv', side_effect=real_load_dotenv):
            config = Config()

        assert config.webhook_url == "https://from-dotenv.com/webhook"

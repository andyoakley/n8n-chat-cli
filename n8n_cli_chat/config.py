"""Configuration module for n8n CLI Chat."""

import os
import sys
from typing import Optional
from dotenv import load_dotenv


class Config:
    """Configuration class for n8n CLI Chat."""

    def __init__(self):
        """Initialize configuration by loading environment variables."""
        # Load .env file if it exists
        load_dotenv()

        # Required configuration
        self.webhook_url: Optional[str] = os.getenv("N8N_WEBHOOK_URL")

        # Optional authentication
        self.auth_username: Optional[str] = os.getenv("N8N_AUTH_USERNAME")
        self.auth_password: Optional[str] = os.getenv("N8N_AUTH_PASSWORD")

        # Optional configuration with defaults
        self.message_field: str = os.getenv("N8N_MESSAGE_FIELD", "message")
        self.response_field: str = os.getenv("N8N_RESPONSE_FIELD", "response")
        self.timeout: int = int(os.getenv("N8N_TIMEOUT", "30"))
        self.max_message_length: int = int(os.getenv("N8N_MAX_MESSAGE_LENGTH", "10000"))

    def validate(self) -> None:
        """Validate required configuration.

        Raises:
            SystemExit: If required configuration is missing or invalid.
        """
        if not self.webhook_url:
            print("\nError: N8N_WEBHOOK_URL environment variable is not set.\n")
            print("To use n8n CLI Chat, set your webhook URL:")
            print('  export N8N_WEBHOOK_URL="https://your-instance.com/webhook/chat"')
            print("\nOr create a .env file with:")
            print("  N8N_WEBHOOK_URL=https://your-instance.com/webhook/chat")
            print("\nThen run: python -m n8n_cli_chat\n")
            sys.exit(1)

        # Basic URL validation
        if not (self.webhook_url.startswith("http://") or self.webhook_url.startswith("https://")):
            print(f"\nError: Invalid webhook URL format: {self.webhook_url}")
            print("URL must start with http:// or https://\n")
            sys.exit(1)


def load_config() -> Config:
    """Load and validate configuration.

    Returns:
        Config: Validated configuration object.
    """
    config = Config()
    config.validate()
    return config

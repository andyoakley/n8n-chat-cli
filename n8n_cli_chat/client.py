"""Webhook client module for n8n CLI Chat."""

import requests
from requests.auth import HTTPBasicAuth
from typing import Any, Dict, Optional, Tuple


class WebhookClientError(Exception):
    """Base exception for webhook client errors."""
    pass


class WebhookConnectionError(WebhookClientError):
    """Exception raised for connection errors."""
    pass


class WebhookTimeoutError(WebhookClientError):
    """Exception raised for timeout errors."""
    pass


class WebhookResponseError(WebhookClientError):
    """Exception raised for response parsing errors."""
    pass


class WebhookClient:
    """Client for communicating with n8n AI agent via webhooks."""

    def __init__(
        self,
        webhook_url: str,
        timeout: int = 30,
        message_field: str = "message",
        response_field: str = "response",
        auth_username: Optional[str] = None,
        auth_password: Optional[str] = None
    ):
        """Initialize the webhook client.

        Args:
            webhook_url: The n8n webhook URL.
            timeout: Request timeout in seconds (default: 30).
            message_field: JSON field name for user message (default: "message").
            response_field: JSON field name for AI response (default: "response").
            auth_username: Optional username for HTTP Basic Authentication.
            auth_password: Optional password for HTTP Basic Authentication.
        """
        self.webhook_url = webhook_url
        self.timeout = timeout
        self.message_field = message_field
        self.response_field = response_field
        self.auth_username = auth_username
        self.auth_password = auth_password

    def send_message(self, user_input: str) -> str:
        """Send a message to the n8n webhook and return the response.

        Args:
            user_input: The user's message text.

        Returns:
            str: The AI agent's response text.

        Raises:
            WebhookConnectionError: If connection fails.
            WebhookTimeoutError: If request times out.
            WebhookResponseError: If response is invalid or cannot be parsed.
        """
        try:
            # Prepare the payload
            payload = self._prepare_payload(user_input)

            # Prepare authentication if credentials are provided
            auth = None
            if self.auth_username and self.auth_password:
                auth = HTTPBasicAuth(self.auth_username, self.auth_password)

            # Send POST request
            response = requests.post(
                self.webhook_url,
                json=payload,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"},
                auth=auth
            )

            # Check for HTTP errors
            if response.status_code >= 400:
                raise WebhookResponseError(
                    f"n8n agent returned an error (HTTP {response.status_code}). "
                    "Please verify webhook configuration."
                )

            # Parse and return the response
            return self._parse_response(response.json())

        except requests.exceptions.Timeout:
            raise WebhookTimeoutError(
                f"The request took too long (>{self.timeout}s). "
                "The n8n agent may be slow or offline."
            )
        except requests.exceptions.ConnectionError as e:
            raise WebhookConnectionError(
                f"Could not connect to the n8n agent. "
                f"Please check your webhook URL and network connection.\n"
                f"Webhook URL: {self.webhook_url}"
            )
        except requests.exceptions.RequestException as e:
            raise WebhookConnectionError(f"Request failed: {str(e)}")
        except ValueError as e:
            # JSON parsing error
            raise WebhookResponseError(f"Received invalid JSON response: {str(e)}")

    def _prepare_payload(self, message: str) -> Dict[str, Any]:
        """Prepare the JSON payload for the webhook request.

        Args:
            message: The user's message text.

        Returns:
            dict: The JSON payload.
        """
        return {self.message_field: message}

    def _parse_response(self, response_data: Any) -> str:
        """Parse the webhook response and extract the AI response text.

        Args:
            response_data: The JSON response from the webhook.

        Returns:
            str: The AI agent's response text.

        Raises:
            WebhookResponseError: If response cannot be parsed.
        """
        if not isinstance(response_data, dict):
            # If response is a string, return it directly
            if isinstance(response_data, str):
                return response_data
            raise WebhookResponseError(
                f"Expected JSON object, got {type(response_data).__name__}"
            )

        # Try the configured response field first
        if self.response_field in response_data:
            return str(response_data[self.response_field])

        # Try common alternative field names
        common_fields = ["output", "message", "text", "result", "answer", "reply"]
        for field in common_fields:
            if field in response_data:
                return str(response_data[field])

        # If no known field found, raise error with available fields
        available_fields = list(response_data.keys())
        raise WebhookResponseError(
            f"Could not find response in webhook output. "
            f"Looking for '{self.response_field}' but found fields: {available_fields}\n"
            f"You can set N8N_RESPONSE_FIELD environment variable to specify the correct field."
        )

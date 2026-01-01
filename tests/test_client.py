"""Tests for the webhook client module."""

import json
import pytest
import responses
from requests.exceptions import Timeout, ConnectionError as RequestsConnectionError

from n8n_cli_chat.client import (
    WebhookClient,
    WebhookConnectionError,
    WebhookTimeoutError,
    WebhookResponseError,
)


class TestWebhookClient:
    """Test suite for WebhookClient class."""

    def test_init_default_values(self):
        """Test client initialization with default values."""
        client = WebhookClient(webhook_url="https://example.com/webhook")

        assert client.webhook_url == "https://example.com/webhook"
        assert client.timeout == 30
        assert client.message_field == "message"
        assert client.response_field == "response"
        assert client.auth_username is None
        assert client.auth_password is None

    def test_init_custom_values(self):
        """Test client initialization with custom values."""
        client = WebhookClient(
            webhook_url="https://example.com/webhook",
            timeout=60,
            message_field="input",
            response_field="output"
        )

        assert client.webhook_url == "https://example.com/webhook"
        assert client.timeout == 60
        assert client.message_field == "input"
        assert client.response_field == "output"

    def test_init_with_auth(self):
        """Test client initialization with authentication."""
        client = WebhookClient(
            webhook_url="https://example.com/webhook",
            auth_username="testuser",
            auth_password="testpass"
        )

        assert client.auth_username == "testuser"
        assert client.auth_password == "testpass"

    @responses.activate
    def test_send_message_success_default_field(self):
        """Test successful message sending with default response field."""
        responses.add(
            responses.POST,
            "https://example.com/webhook",
            json={"response": "Hello from AI"},
            status=200
        )

        client = WebhookClient(webhook_url="https://example.com/webhook")
        result = client.send_message("Hello")

        assert result == "Hello from AI"
        assert len(responses.calls) == 1
        assert json.loads(responses.calls[0].request.body) == {"message": "Hello"}

    @responses.activate
    def test_send_message_success_custom_fields(self):
        """Test successful message sending with custom field names."""
        responses.add(
            responses.POST,
            "https://example.com/webhook",
            json={"output": "AI response"},
            status=200
        )

        client = WebhookClient(
            webhook_url="https://example.com/webhook",
            message_field="input",
            response_field="output"
        )
        result = client.send_message("Test message")

        assert result == "AI response"
        assert json.loads(responses.calls[0].request.body) == {"input": "Test message"}

    @responses.activate
    def test_send_message_alternative_response_fields(self):
        """Test message sending with alternative response field names."""
        test_cases = [
            {"text": "Response 1"},
            {"message": "Response 2"},
            {"output": "Response 3"},
            {"result": "Response 4"},
            {"answer": "Response 5"},
            {"reply": "Response 6"},
        ]

        for test_data in test_cases:
            responses.reset()
            responses.add(
                responses.POST,
                "https://example.com/webhook",
                json=test_data,
                status=200
            )

            client = WebhookClient(webhook_url="https://example.com/webhook")
            result = client.send_message("Test")

            assert result == list(test_data.values())[0]

    @responses.activate
    def test_send_message_with_basic_auth(self):
        """Test message sending with HTTP Basic Authentication."""
        import base64

        responses.add(
            responses.POST,
            "https://example.com/webhook",
            json={"response": "Authenticated response"},
            status=200
        )

        client = WebhookClient(
            webhook_url="https://example.com/webhook",
            auth_username="testuser",
            auth_password="testpass"
        )
        result = client.send_message("Hello")

        assert result == "Authenticated response"

        # Verify the Authorization header was sent
        request = responses.calls[0].request
        assert "Authorization" in request.headers

        # Verify it's Basic auth with correct credentials
        auth_header = request.headers["Authorization"]
        assert auth_header.startswith("Basic ")

        # Decode and verify credentials
        encoded_creds = auth_header.split(" ")[1]
        decoded_creds = base64.b64decode(encoded_creds).decode("utf-8")
        assert decoded_creds == "testuser:testpass"

    @responses.activate
    def test_send_message_without_auth(self):
        """Test message sending without authentication."""
        responses.add(
            responses.POST,
            "https://example.com/webhook",
            json={"response": "Public response"},
            status=200
        )

        client = WebhookClient(webhook_url="https://example.com/webhook")
        result = client.send_message("Hello")

        assert result == "Public response"

        # Verify no Authorization header was sent
        request = responses.calls[0].request
        assert "Authorization" not in request.headers

    @responses.activate
    def test_send_message_string_response(self):
        """Test handling of plain string response."""
        responses.add(
            responses.POST,
            "https://example.com/webhook",
            body="Plain text response",
            status=200
        )

        client = WebhookClient(webhook_url="https://example.com/webhook")

        # Should raise WebhookConnectionError for invalid JSON (caught as RequestException)
        with pytest.raises((WebhookResponseError, WebhookConnectionError)):
            client.send_message("Hello")

    @responses.activate
    def test_send_message_http_error(self):
        """Test handling of HTTP error responses."""
        responses.add(
            responses.POST,
            "https://example.com/webhook",
            json={"error": "Server error"},
            status=500
        )

        client = WebhookClient(webhook_url="https://example.com/webhook")

        with pytest.raises(WebhookResponseError) as exc_info:
            client.send_message("Hello")

        assert "HTTP 500" in str(exc_info.value)

    @responses.activate
    def test_send_message_timeout(self):
        """Test handling of request timeout."""
        responses.add(
            responses.POST,
            "https://example.com/webhook",
            body=Timeout("Request timed out")
        )

        client = WebhookClient(webhook_url="https://example.com/webhook", timeout=5)

        with pytest.raises(WebhookTimeoutError) as exc_info:
            client.send_message("Hello")

        assert ">5s" in str(exc_info.value)

    @responses.activate
    def test_send_message_connection_error(self):
        """Test handling of connection error."""
        responses.add(
            responses.POST,
            "https://example.com/webhook",
            body=RequestsConnectionError("Connection failed")
        )

        client = WebhookClient(webhook_url="https://example.com/webhook")

        with pytest.raises(WebhookConnectionError) as exc_info:
            client.send_message("Hello")

        assert "Could not connect" in str(exc_info.value)

    @responses.activate
    def test_send_message_invalid_json_response(self):
        """Test handling of invalid JSON response."""
        responses.add(
            responses.POST,
            "https://example.com/webhook",
            body="Not valid JSON",
            status=200,
            content_type="application/json"
        )

        client = WebhookClient(webhook_url="https://example.com/webhook")

        with pytest.raises((WebhookResponseError, WebhookConnectionError)) as exc_info:
            client.send_message("Hello")

        # The error message could be about invalid JSON or request failure
        assert "invalid JSON" in str(exc_info.value).lower() or "request failed" in str(exc_info.value).lower()

    @responses.activate
    def test_send_message_missing_response_field(self):
        """Test handling of missing response field in JSON."""
        responses.add(
            responses.POST,
            "https://example.com/webhook",
            json={"unknown_field": "Some value"},
            status=200
        )

        client = WebhookClient(webhook_url="https://example.com/webhook")

        with pytest.raises(WebhookResponseError) as exc_info:
            client.send_message("Hello")

        assert "Could not find response" in str(exc_info.value)
        assert "unknown_field" in str(exc_info.value)

    def test_prepare_payload(self):
        """Test payload preparation."""
        client = WebhookClient(
            webhook_url="https://example.com/webhook",
            message_field="custom_field"
        )

        payload = client._prepare_payload("Test message")

        assert payload == {"custom_field": "Test message"}

    def test_parse_response_dict_with_correct_field(self):
        """Test response parsing with correct field."""
        client = WebhookClient(
            webhook_url="https://example.com/webhook",
            response_field="ai_response"
        )

        result = client._parse_response({"ai_response": "Hello"})

        assert result == "Hello"

    def test_parse_response_string(self):
        """Test response parsing with direct string."""
        client = WebhookClient(webhook_url="https://example.com/webhook")

        result = client._parse_response("Direct string response")

        assert result == "Direct string response"

    def test_parse_response_invalid_type(self):
        """Test response parsing with invalid type."""
        client = WebhookClient(webhook_url="https://example.com/webhook")

        with pytest.raises(WebhookResponseError) as exc_info:
            client._parse_response([1, 2, 3])

        assert "Expected JSON object, got list" in str(exc_info.value)

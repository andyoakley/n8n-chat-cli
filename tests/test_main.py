"""Tests for the main module."""

import pytest
from unittest.mock import patch, MagicMock, call

from n8n_cli_chat.main import chat_loop, main
from n8n_cli_chat.client import (
    WebhookClient,
    WebhookConnectionError,
    WebhookTimeoutError,
    WebhookResponseError,
)


class TestChatLoop:
    """Test suite for chat_loop function."""

    @patch('n8n_cli_chat.main.thinking_spinner')
    @patch('n8n_cli_chat.main.display_ai_response')
    @patch('n8n_cli_chat.main.get_user_input')
    @patch('n8n_cli_chat.main.display_welcome')
    @patch('n8n_cli_chat.main.display_goodbye')
    def test_chat_loop_exit_command(
        self, mock_goodbye, mock_welcome, mock_input, mock_display, mock_spinner
    ):
        """Test chat loop exits on 'exit' command."""
        mock_input.return_value = "exit"
        mock_client = MagicMock(spec=WebhookClient)

        chat_loop(mock_client)

        mock_welcome.assert_called_once()
        mock_goodbye.assert_called_once()
        mock_client.send_message.assert_not_called()

    @patch('n8n_cli_chat.main.thinking_spinner')
    @patch('n8n_cli_chat.main.display_ai_response')
    @patch('n8n_cli_chat.main.get_user_input')
    @patch('n8n_cli_chat.main.display_welcome')
    @patch('n8n_cli_chat.main.display_goodbye')
    def test_chat_loop_quit_command(
        self, mock_goodbye, mock_welcome, mock_input, mock_display, mock_spinner
    ):
        """Test chat loop exits on 'quit' command."""
        mock_input.return_value = "quit"
        mock_client = MagicMock(spec=WebhookClient)

        chat_loop(mock_client)

        mock_welcome.assert_called_once()
        mock_goodbye.assert_called_once()

    @patch('n8n_cli_chat.main.thinking_spinner')
    @patch('n8n_cli_chat.main.display_ai_response')
    @patch('n8n_cli_chat.main.get_user_input')
    @patch('n8n_cli_chat.main.display_welcome')
    @patch('n8n_cli_chat.main.display_goodbye')
    def test_chat_loop_bye_command(
        self, mock_goodbye, mock_welcome, mock_input, mock_display, mock_spinner
    ):
        """Test chat loop exits on 'bye' command."""
        mock_input.return_value = "bye"
        mock_client = MagicMock(spec=WebhookClient)

        chat_loop(mock_client)

        mock_welcome.assert_called_once()
        mock_goodbye.assert_called_once()

    @patch('n8n_cli_chat.main.thinking_spinner')
    @patch('n8n_cli_chat.main.display_ai_response')
    @patch('n8n_cli_chat.main.get_user_input')
    @patch('n8n_cli_chat.main.display_welcome')
    @patch('n8n_cli_chat.main.display_goodbye')
    def test_chat_loop_empty_input(
        self, mock_goodbye, mock_welcome, mock_input, mock_display, mock_spinner
    ):
        """Test chat loop skips empty input."""
        mock_input.side_effect = ["", "exit"]
        mock_client = MagicMock(spec=WebhookClient)

        chat_loop(mock_client)

        mock_client.send_message.assert_not_called()

    @patch('n8n_cli_chat.main.thinking_spinner')
    @patch('n8n_cli_chat.main.display_ai_response')
    @patch('n8n_cli_chat.main.get_user_input')
    @patch('n8n_cli_chat.main.display_welcome')
    @patch('n8n_cli_chat.main.display_goodbye')
    def test_chat_loop_successful_message(
        self, mock_goodbye, mock_welcome, mock_input, mock_display, mock_spinner
    ):
        """Test successful message sending in chat loop."""
        mock_input.side_effect = ["Hello", "exit"]
        mock_client = MagicMock(spec=WebhookClient)
        mock_client.send_message.return_value = "Hi there!"
        mock_spinner_instance = MagicMock()
        mock_spinner.return_value.__enter__ = MagicMock(return_value=mock_spinner_instance)
        mock_spinner.return_value.__exit__ = MagicMock(return_value=None)

        chat_loop(mock_client)

        mock_client.send_message.assert_called_once_with("Hello")
        mock_display.assert_called_once_with("Hi there!")
        mock_spinner.assert_called()

    @patch('n8n_cli_chat.main.thinking_spinner')
    @patch('n8n_cli_chat.main.display_error')
    @patch('n8n_cli_chat.main.get_user_input')
    @patch('n8n_cli_chat.main.display_welcome')
    @patch('n8n_cli_chat.main.display_goodbye')
    def test_chat_loop_timeout_error(
        self, mock_goodbye, mock_welcome, mock_input, mock_error, mock_spinner
    ):
        """Test handling of timeout error in chat loop."""
        mock_input.side_effect = ["Hello", "exit"]
        mock_client = MagicMock(spec=WebhookClient)
        mock_client.send_message.side_effect = WebhookTimeoutError("Timeout!")
        mock_spinner_instance = MagicMock()
        mock_spinner.return_value.__enter__ = MagicMock(return_value=mock_spinner_instance)
        mock_spinner.return_value.__exit__ = MagicMock(return_value=None)

        chat_loop(mock_client)

        mock_error.assert_called_with("Timeout!")

    @patch('n8n_cli_chat.main.thinking_spinner')
    @patch('n8n_cli_chat.main.display_error')
    @patch('n8n_cli_chat.main.get_user_input')
    @patch('n8n_cli_chat.main.display_welcome')
    @patch('n8n_cli_chat.main.display_goodbye')
    def test_chat_loop_connection_error(
        self, mock_goodbye, mock_welcome, mock_input, mock_error, mock_spinner
    ):
        """Test handling of connection error in chat loop."""
        mock_input.side_effect = ["Hello", "exit"]
        mock_client = MagicMock(spec=WebhookClient)
        mock_client.send_message.side_effect = WebhookConnectionError("Connection failed!")
        mock_spinner_instance = MagicMock()
        mock_spinner.return_value.__enter__ = MagicMock(return_value=mock_spinner_instance)
        mock_spinner.return_value.__exit__ = MagicMock(return_value=None)

        chat_loop(mock_client)

        mock_error.assert_called_with("Connection failed!")

    @patch('n8n_cli_chat.main.thinking_spinner')
    @patch('n8n_cli_chat.main.display_error')
    @patch('n8n_cli_chat.main.get_user_input')
    @patch('n8n_cli_chat.main.display_welcome')
    @patch('n8n_cli_chat.main.display_goodbye')
    def test_chat_loop_response_error(
        self, mock_goodbye, mock_welcome, mock_input, mock_error, mock_spinner
    ):
        """Test handling of response error in chat loop."""
        mock_input.side_effect = ["Hello", "exit"]
        mock_client = MagicMock(spec=WebhookClient)
        mock_client.send_message.side_effect = WebhookResponseError("Invalid response!")
        mock_spinner_instance = MagicMock()
        mock_spinner.return_value.__enter__ = MagicMock(return_value=mock_spinner_instance)
        mock_spinner.return_value.__exit__ = MagicMock(return_value=None)

        chat_loop(mock_client)

        mock_error.assert_called_with("Invalid response!")

    @patch('n8n_cli_chat.main.thinking_spinner')
    @patch('n8n_cli_chat.main.display_error')
    @patch('n8n_cli_chat.main.get_user_input')
    @patch('n8n_cli_chat.main.display_welcome')
    @patch('n8n_cli_chat.main.display_goodbye')
    def test_chat_loop_keyboard_interrupt(
        self, mock_goodbye, mock_welcome, mock_input, mock_error, mock_spinner
    ):
        """Test handling of KeyboardInterrupt in chat loop."""
        mock_input.side_effect = KeyboardInterrupt()

        mock_client = MagicMock(spec=WebhookClient)

        chat_loop(mock_client)

        mock_goodbye.assert_called_once()

    @patch('n8n_cli_chat.main.thinking_spinner')
    @patch('n8n_cli_chat.main.display_error')
    @patch('n8n_cli_chat.main.get_user_input')
    @patch('n8n_cli_chat.main.display_welcome')
    @patch('n8n_cli_chat.main.display_goodbye')
    def test_chat_loop_unexpected_error(
        self, mock_goodbye, mock_welcome, mock_input, mock_error, mock_spinner
    ):
        """Test handling of unexpected error in chat loop."""
        mock_input.side_effect = ["Hello", "exit"]
        mock_client = MagicMock(spec=WebhookClient)
        mock_client.send_message.side_effect = Exception("Unexpected error!")
        mock_spinner_instance = MagicMock()
        mock_spinner.return_value.__enter__ = MagicMock(return_value=mock_spinner_instance)
        mock_spinner.return_value.__exit__ = MagicMock(return_value=None)

        chat_loop(mock_client)

        assert mock_error.called
        error_message = mock_error.call_args[0][0]
        assert "Unexpected error" in error_message


class TestMain:
    """Test suite for main function."""

    @patch('n8n_cli_chat.main.chat_loop')
    @patch('n8n_cli_chat.main.WebhookClient')
    @patch('n8n_cli_chat.main.load_config')
    def test_main_success(self, mock_load_config, mock_client_class, mock_chat_loop):
        """Test successful main execution."""
        mock_config = MagicMock()
        mock_config.webhook_url = "https://example.com/webhook"
        mock_config.timeout = 30
        mock_config.message_field = "message"
        mock_config.response_field = "response"
        mock_config.auth_username = None
        mock_config.auth_password = None
        mock_load_config.return_value = mock_config

        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        main()

        mock_load_config.assert_called_once()
        mock_client_class.assert_called_once_with(
            webhook_url="https://example.com/webhook",
            timeout=30,
            message_field="message",
            response_field="response",
            auth_username=None,
            auth_password=None
        )
        mock_chat_loop.assert_called_once_with(mock_client)

    @patch('n8n_cli_chat.main.display_goodbye')
    @patch('n8n_cli_chat.main.load_config')
    def test_main_keyboard_interrupt(self, mock_load_config, mock_goodbye):
        """Test main handles KeyboardInterrupt."""
        mock_load_config.side_effect = KeyboardInterrupt()

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == 0
        mock_goodbye.assert_called_once()

    @patch('n8n_cli_chat.main.display_error')
    @patch('n8n_cli_chat.main.load_config')
    def test_main_unexpected_error(self, mock_load_config, mock_error):
        """Test main handles unexpected errors."""
        mock_load_config.side_effect = Exception("Fatal error!")

        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == 1
        mock_error.assert_called_once()
        assert "Fatal error" in mock_error.call_args[0][0]

"""Tests for the UI module."""

import pytest
from unittest.mock import patch, MagicMock
from colorama import Fore, Style

from n8n_cli_chat.ui import (
    display_welcome,
    display_user_message,
    display_ai_response,
    display_error,
    display_goodbye,
    get_user_input,
    thinking_spinner,
)


class TestUIDisplayFunctions:
    """Test suite for UI display functions."""

    def test_display_welcome(self, capsys):
        """Test welcome message display."""
        display_welcome()

        captured = capsys.readouterr()
        assert "n8n CLI Chat" in captured.out
        assert "exit" in captured.out

    def test_display_user_message(self, capsys):
        """Test user message display."""
        display_user_message("Hello, AI!")

        captured = capsys.readouterr()
        assert "You:" in captured.out
        assert "Hello, AI!" in captured.out

    def test_display_ai_response(self, capsys):
        """Test AI response display."""
        display_ai_response("Hello, human!")

        captured = capsys.readouterr()
        assert "Agent:" in captured.out
        assert "Hello, human!" in captured.out

    def test_display_error(self, capsys):
        """Test error message display."""
        display_error("Something went wrong")

        captured = capsys.readouterr()
        assert "Error:" in captured.out
        assert "Something went wrong" in captured.out

    def test_display_goodbye(self, capsys):
        """Test goodbye message display."""
        display_goodbye()

        captured = capsys.readouterr()
        assert "Goodbye!" in captured.out


class TestGetUserInput:
    """Test suite for get_user_input function."""

    @patch('n8n_cli_chat.ui._session')
    def test_get_user_input_normal(self, mock_session):
        """Test normal user input."""
        mock_session.prompt.return_value = "  Hello  "

        result = get_user_input()

        assert result == "Hello"
        mock_session.prompt.assert_called_once()

    @patch('n8n_cli_chat.ui._session')
    def test_get_user_input_empty(self, mock_session):
        """Test empty user input."""
        mock_session.prompt.return_value = "   "

        result = get_user_input()

        assert result == ""

    @patch('n8n_cli_chat.ui._session')
    def test_get_user_input_eof(self, mock_session):
        """Test handling of EOF (Ctrl+D)."""
        mock_session.prompt.side_effect = EOFError()

        result = get_user_input()

        assert result == "exit"

    @patch('n8n_cli_chat.ui._session')
    def test_get_user_input_keyboard_interrupt(self, mock_session):
        """Test handling of KeyboardInterrupt (Ctrl+C)."""
        mock_session.prompt.side_effect = KeyboardInterrupt()

        result = get_user_input()

        assert result == "exit"

    @patch('n8n_cli_chat.ui._session')
    def test_get_user_input_strips_whitespace(self, mock_session):
        """Test that input is properly stripped."""
        mock_session.prompt.return_value = "\n\t  Test message  \t\n"

        result = get_user_input()

        assert result == "Test message"

    @patch('n8n_cli_chat.ui._session')
    def test_get_user_input_preserves_internal_whitespace(self, mock_session):
        """Test that internal whitespace is preserved."""
        mock_session.prompt.return_value = "Hello    World"

        result = get_user_input()

        assert result == "Hello    World"


class TestThinkingSpinner:
    """Test suite for thinking_spinner function."""

    def test_thinking_spinner_returns_context_manager(self):
        """Test that thinking_spinner returns a context manager."""
        spinner = thinking_spinner()

        assert hasattr(spinner, '__enter__')
        assert hasattr(spinner, '__exit__')

    def test_thinking_spinner_can_be_used_as_context_manager(self):
        """Test that spinner can be used in with statement."""
        try:
            with thinking_spinner():
                pass
        except Exception as e:
            pytest.fail(f"Spinner context manager failed: {e}")

    @patch('n8n_cli_chat.ui.yaspin')
    def test_thinking_spinner_configuration(self, mock_yaspin):
        """Test that spinner is configured correctly."""
        mock_spinner_instance = MagicMock()
        mock_yaspin.return_value = mock_spinner_instance

        result = thinking_spinner()

        mock_yaspin.assert_called_once()
        call_kwargs = mock_yaspin.call_args.kwargs

        assert 'text' in call_kwargs or len(mock_yaspin.call_args.args) >= 2
        assert call_kwargs.get('color') == 'yellow'

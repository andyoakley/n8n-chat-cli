"""Main module for n8n CLI Chat."""

import sys
from .config import load_config
from .client import (
    WebhookClient,
    WebhookConnectionError,
    WebhookTimeoutError,
    WebhookResponseError,
)
from .ui import (
    display_welcome,
    display_user_message,
    display_ai_response,
    display_error,
    display_goodbye,
    get_user_input,
    thinking_spinner,
)


def chat_loop(client: WebhookClient) -> None:
    """Run the interactive chat loop.

    Args:
        client: The webhook client instance.
    """
    display_welcome()

    while True:
        try:
            # Get user input
            user_input = get_user_input()

            # Check for exit commands
            if user_input.lower() in ["exit", "quit", "bye"]:
                break

            # Skip empty input
            if not user_input:
                continue

            # Send message and display response
            try:
                with thinking_spinner():
                    response = client.send_message(user_input)
                display_ai_response(response)
            except WebhookTimeoutError as e:
                display_error(str(e))
            except WebhookConnectionError as e:
                display_error(str(e))
            except WebhookResponseError as e:
                display_error(str(e))

        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully
            print()  # New line after ^C
            break
        except Exception as e:
            # Catch any unexpected errors and continue
            display_error(f"Unexpected error: {str(e)}")

    display_goodbye()


def main() -> None:
    """Main entry point for the CLI application."""
    try:
        # Load and validate configuration
        config = load_config()

        # Create webhook client
        client = WebhookClient(
            webhook_url=config.webhook_url,
            timeout=config.timeout,
            message_field=config.message_field,
            response_field=config.response_field,
            auth_username=config.auth_username,
            auth_password=config.auth_password,
        )

        # Run the chat loop
        chat_loop(client)

    except KeyboardInterrupt:
        print()  # New line after ^C
        display_goodbye()
        sys.exit(0)
    except Exception as e:
        display_error(f"Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()

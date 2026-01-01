"""UI module for n8n CLI Chat with colored output."""

from colorama import Fore, Style, init
from prompt_toolkit import PromptSession
from prompt_toolkit.history import InMemoryHistory
from prompt_toolkit.formatted_text import ANSI
from yaspin import yaspin
from yaspin.spinners import Spinners


# Initialize colorama for cross-platform colored output
init(autoreset=True)

# Create a session with history for input
_session = PromptSession(history=InMemoryHistory())


def display_welcome() -> None:
    """Display welcome message with instructions."""
    print(f"\n{Fore.YELLOW}{Style.BRIGHT}n8n CLI Chat{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}{'━' * 40}{Style.RESET_ALL}")
    print(f"{Fore.WHITE}Type 'exit' to quit the chat.{Style.RESET_ALL}\n")


def display_user_message(text: str) -> None:
    """Display user message in cyan color.

    Args:
        text: The user's message text.
    """
    print(f"{Fore.CYAN}You: {text}{Style.RESET_ALL}")


def display_ai_response(text: str) -> None:
    """Display AI agent response in green color.

    Args:
        text: The AI agent's response text.
    """
    print(f"{Fore.GREEN}Agent: {text}{Style.RESET_ALL}")


def display_error(text: str) -> None:
    """Display error message in red color.

    Args:
        text: The error message text.
    """
    print(f"{Fore.RED}Error: {text}{Style.RESET_ALL}")


def display_goodbye() -> None:
    """Display goodbye message."""
    print(f"\n{Fore.YELLOW}Goodbye!{Style.RESET_ALL}\n")


def get_user_input() -> str:
    """Get input from user with colored prompt and history support.

    Returns:
        str: The user's input text.
    """
    try:
        user_input = _session.prompt(ANSI(f"{Fore.CYAN}You: {Style.RESET_ALL}"))
        return user_input.strip()
    except (EOFError, KeyboardInterrupt):
        # Handle EOF (Ctrl+D) or Ctrl+C
        return "exit"


def thinking_spinner():
    """Create a spinner to show thinking/processing status.

    Returns:
        yaspin context manager with spinner configuration.
    """
    return yaspin(
        Spinners.dots12,
        text=f"{Fore.YELLOW}Thinking...{Style.RESET_ALL}",
        color="yellow"
    )

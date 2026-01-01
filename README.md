# n8n CLI Chat

A minimal command-line client to chat with n8n AI agents via webhooks, featuring colored output and simple configuration.

## Features

- Interactive chat interface with colored output
- Command history with up/down arrow keys
- Loading indicator during API requests
- Simple environment-based configuration
- Graceful error handling
- Cross-platform support (Windows, macOS, Linux)

## Installation

This project uses [uv](https://github.com/astral-sh/uv) for fast, reliable Python package management.

1. Clone or download this repository
2. Install the package in development mode:

```bash
cd n8n-cli-chat
uv pip install -e .
```

Alternatively, install dependencies directly:

```bash
uv pip install -r requirements.txt
```

## Configuration

The CLI requires your n8n webhook URL to be set as an environment variable.

### Option 1: Environment Variable

```bash
export N8N_WEBHOOK_URL="https://your-n8n-instance.com/webhook/chat"
```

### Option 2: .env File

Create a `.env` file in the project directory:

```
N8N_WEBHOOK_URL=https://your-n8n-instance.com/webhook/chat
```

See `.env.example` for a template.

### Optional Configuration

You can customize the behavior with additional environment variables:

#### HTTP Basic Authentication

If your webhook requires authentication, you can provide credentials:

- `N8N_AUTH_USERNAME` - Username for HTTP Basic Authentication
- `N8N_AUTH_PASSWORD` - Password for HTTP Basic Authentication

Example `.env` configuration:
```
N8N_WEBHOOK_URL=https://your-n8n-instance.com/webhook/chat
N8N_AUTH_USERNAME=your-username
N8N_AUTH_PASSWORD=your-password
```

#### Other Options

- `N8N_MESSAGE_FIELD` - JSON field name for user messages (default: "message")
  - **For n8n Chat Trigger nodes, set this to `chatInput`**
- `N8N_RESPONSE_FIELD` - JSON field name for AI responses (default: "response")
- `N8N_TIMEOUT` - Request timeout in seconds (default: 30)
- `N8N_MAX_MESSAGE_LENGTH` - Maximum message length (default: 10000)

**Important for n8n Chat Trigger:** If you're using n8n's Chat Trigger node, add this to your `.env` file:
```
N8N_MESSAGE_FIELD=chatInput
```

## Usage

After installation, run the chat client:

```bash
n8n-chat
```

Or run directly as a Python module:

```bash
python -m n8n_cli_chat
```

### Example Session

```
n8n CLI Chat
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Type 'exit' to quit the chat.

You: Hello, what can you do?
Agent: I can help you with various tasks...

You: Tell me more
Agent: Let me explain...

You: exit
Goodbye!
```

### Exit Commands

You can exit the chat by typing any of:
- `exit`
- `quit`
- `bye`

Or press `Ctrl+C` or `Ctrl+D`.

## How It Works

1. You type a message
2. The message is sent as a JSON POST request to your n8n webhook
3. The n8n workflow processes your message with an AI agent
4. The response is displayed in your terminal with colored output

## Webhook Format

### Request

The CLI sends POST requests with this JSON structure:

```json
{
  "message": "your message here"
}
```

### Expected Response

The n8n webhook should return JSON with the AI response:

```json
{
  "response": "AI agent response here"
}
```

The CLI will automatically try common field names (`response`, `output`, `message`, `text`, `result`) if your webhook uses a different structure. You can also set `N8N_RESPONSE_FIELD` to specify the exact field name.

## Troubleshooting

### "N8N_WEBHOOK_URL environment variable is not set"

Make sure you've set the webhook URL:
```bash
export N8N_WEBHOOK_URL="https://your-instance.com/webhook/chat"
```

Or create a `.env` file with the URL.

### "Could not connect to the n8n agent"

- Check that your webhook URL is correct
- Verify your n8n instance is running and accessible
- Check your network connection

### "Received invalid response from n8n agent"

The webhook might be returning data in an unexpected format. Check:
- Your n8n workflow is configured to return JSON
- The response includes the expected field (default: "response")
- Set `N8N_RESPONSE_FIELD` to match your workflow's output field

## Development

To contribute or modify the code:

1. Install in development mode:
```bash
uv pip install -e .
```

2. Make your changes to the code in `n8n_cli_chat/`

3. Test your changes:
```bash
python -m n8n_cli_chat
```

### Running Tests

The project includes a comprehensive test suite with 55 tests covering all modules.

Install test dependencies:
```bash
uv pip install -r requirements.txt
```

Run all tests:
```bash
uv run pytest
```

Run tests with coverage report:
```bash
uv run pytest --cov=n8n_cli_chat --cov-report=term-missing
```

Run specific test file:
```bash
uv run pytest tests/test_client.py -v
```

The test suite includes:
- **test_client.py** - Tests for webhook client functionality
- **test_config.py** - Tests for configuration loading and validation
- **test_ui.py** - Tests for UI display functions and input handling
- **test_main.py** - Tests for chat loop and main entry point

Current test coverage: **99%**

## Project Structure

```
n8n-cli-chat/
├── n8n_cli_chat/
│   ├── __init__.py      # Package initialization
│   ├── main.py          # Entry point and chat loop
│   ├── client.py        # Webhook communication
│   ├── ui.py            # Colored output
│   └── config.py        # Configuration loading
├── tests/
│   ├── __init__.py      # Tests package
│   ├── conftest.py      # Pytest configuration and fixtures
│   ├── test_client.py   # Client tests
│   ├── test_config.py   # Configuration tests
│   ├── test_ui.py       # UI tests
│   └── test_main.py     # Main module tests
├── requirements.txt     # Python dependencies
├── setup.py            # Package setup
├── pytest.ini          # Pytest configuration
├── README.md           # This file
├── .env.example        # Example environment variables
└── .gitignore         # Git ignore rules
```

## License

MIT

# Contributing to Project-Valine Orchestrator

Thank you for your interest in contributing! This guide will help you get started.

## Development Setup

### Prerequisites

- Python 3.11 or 3.12
- AWS CLI configured with appropriate credentials
- AWS SAM CLI installed
- Git

### Local Environment Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/gcolon75/ghawk75-ai-agent.git
   cd ghawk75-ai-agent/orchestrator
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   make install
   # Or manually:
   pip install -r requirements.txt
   pip install ruff black mypy pytest pytest-asyncio pytest-cov moto
   ```

4. **Set up environment variables:**
   ```bash
   cp samconfig.toml.example samconfig.toml
   # Edit samconfig.toml with your values
   ```

## Development Workflow

### Running Tests

```bash
# Run all tests
make test

# Run specific test file
pytest tests/services/test_run_store.py -v

# Run with coverage
pytest tests/ -v --cov=app --cov-report=html
```

### Code Quality

Before submitting a PR, ensure your code passes all checks:

```bash
# Lint code
make lint

# Format code
make format

# Type check
make type-check

# Run all checks and tests
make lint && make format && make type-check && make test
```

### Building and Testing Locally

```bash
# Build the SAM application
make build

# Test locally with SAM
sam local start-api

# Invoke a specific function
sam local invoke DiscordHandlerFunction -e events/discord-plan.json
```

## Code Standards

### Python Style

- Follow PEP 8 style guidelines
- Use `black` for code formatting (line length: 88)
- Use `ruff` for linting
- Use type hints where appropriate
- Write docstrings for all public functions and classes

### Testing

- Write unit tests for all new functionality
- Aim for >80% code coverage
- Use descriptive test names: `test_<function>_<scenario>`
- Mock external services (AWS, GitHub, Discord)
- Use fixtures for common test data

### Commit Messages

- Use clear, descriptive commit messages
- Start with a verb in present tense (e.g., "Add", "Fix", "Update")
- Reference issue numbers when applicable

Example:
```
Add signature verification for GitHub webhooks

- Implement HMAC-SHA256 verification
- Add tests for signature validation
- Update documentation

Fixes #123
```

## Pull Request Process

1. **Create a feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes and commit:**
   ```bash
   git add .
   git commit -m "Your descriptive commit message"
   ```

3. **Push to your fork:**
   ```bash
   git push origin feature/your-feature-name
   ```

4. **Open a Pull Request:**
   - Provide a clear description of the changes
   - Reference any related issues
   - Ensure all CI checks pass
   - Request review from maintainers

5. **Address review feedback:**
   - Make requested changes
   - Push additional commits
   - Re-request review when ready

## Project Structure

```
orchestrator/
├── app/                    # Lambda function code
│   ├── discord_handler.py  # Discord slash commands
│   ├── github_webhook.py   # GitHub webhook handler
│   ├── scheduler.py        # Scheduled tasks
│   ├── orchestrator/       # Orchestration logic
│   │   └── graph.py        # LangGraph workflow
│   └── services/           # Business logic
│       ├── github.py       # GitHub API wrapper
│       ├── discord.py      # Discord API wrapper
│       └── run_store.py    # DynamoDB persistence
├── tests/                  # Test suite
│   ├── services/          # Service tests
│   ├── handlers/          # Handler tests
│   └── orchestrator/      # Orchestrator tests
├── template.yaml          # SAM template
├── requirements.txt       # Python dependencies
├── pytest.ini            # Pytest configuration
└── Makefile              # Common development tasks
```

## Environment Variables

Required environment variables for local development:

- `DISCORD_BOT_TOKEN`: Discord bot authentication token
- `DISCORD_PUBLIC_KEY`: Discord public key for signature verification
- `GITHUB_TOKEN`: GitHub personal access token
- `GITHUB_WEBHOOK_SECRET`: GitHub webhook secret
- `RUN_STORE_TABLE`: DynamoDB table name
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `STAGE`: Deployment stage (dev, staging, prod)

## Getting Help

- Open an issue for bug reports or feature requests
- Join discussions in GitHub Discussions
- Contact maintainers: @gcolon75

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on the code, not the person
- Help others learn and grow

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.

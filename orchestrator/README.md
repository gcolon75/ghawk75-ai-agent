# Project-Valine Orchestrator

AWS Lambda-based orchestrator for managing AI agent workflows via Discord and GitHub webhooks.

## Overview

The Project-Valine Orchestrator coordinates AI agent tasks triggered by Discord slash commands and GitHub webhook events. It uses AWS Lambda for serverless execution, DynamoDB for state persistence, and LangGraph for workflow orchestration.

## Architecture

- **Discord Handler**: Processes slash commands (`/plan`, `/approve`, `/status`, `/ship`)
- **GitHub Webhook**: Responds to PR events, issue comments, and other GitHub triggers
- **Scheduler**: Runs periodic tasks (status checks, cleanup, etc.)
- **Orchestrator Graph**: LangGraph-based workflow engine for multi-step agent tasks
- **Services**: Shared business logic for GitHub, Discord, and run storage

## Discord Commands

- `/plan <description>` - Create a new task plan from a description
- `/approve <run_id>` - Approve a planned task to execute
- `/status [run_id]` - Check status of a run (or all active runs)
- `/ship <run_id>` - Deploy/ship completed work

## Directory Structure

```
orchestrator/
├── .gitignore              # Python/AWS SAM ignores
├── requirements.txt        # Python dependencies
├── template.yaml           # AWS SAM template
├── README.md              # This file
└── app/
    ├── discord_handler.py  # Discord slash command handler
    ├── github_webhook.py   # GitHub webhook handler
    ├── scheduler.py        # Scheduled task handler
    ├── orchestrator/
    │   ├── __init__.py
    │   └── graph.py        # LangGraph workflow definition
    └── services/
        ├── __init__.py
        ├── github.py       # GitHub API service
        ├── discord.py      # Discord API service
        └── run_store.py    # DynamoDB persistence layer
```

## Setup

### Prerequisites

- Python 3.11+
- AWS CLI configured
- AWS SAM CLI installed
- Discord bot token
- GitHub personal access token

### Local Development

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set environment variables:
   ```bash
   export DISCORD_BOT_TOKEN=your_token
   export GITHUB_TOKEN=your_token
   export RUN_STORE_TABLE=project-valine-runs
   ```

3. Test locally with SAM:
   ```bash
   sam build
   sam local start-api
   ```

### Deployment

1. Build the application:
   ```bash
   sam build
   ```

2. Deploy to AWS:
   ```bash
   sam deploy --guided
   ```

3. Note the output URLs for Discord and GitHub webhooks

### Configure Discord Bot

1. In Discord Developer Portal, add webhook URL to your bot's interactions endpoint
2. Register slash commands:
   - `/plan` - Create new orchestration plan
   - `/approve` - Approve pending plan
   - `/status` - Check run status
   - `/ship` - Deploy completed work

### Configure GitHub Webhooks

1. In your GitHub repository settings, add webhook:
   - Payload URL: Use GitHubWebhookUrl from deployment output
   - Content type: `application/json`
   - Events: Pull requests, Issues, Issue comments

## Implementation Roadmap

### Phase 1: Scaffolding (Current)
- [x] Create directory structure
- [x] Define AWS SAM template
- [x] Scaffold handler stubs
- [x] Document architecture

### Phase 2: Core Services
- [ ] Implement DynamoDB run store
- [ ] Implement GitHub API service
- [ ] Implement Discord API service
- [ ] Add error handling and logging

### Phase 3: Orchestration Logic
- [ ] Define LangGraph workflow nodes
- [ ] Implement planning logic
- [ ] Implement approval flow
- [ ] Implement execution monitoring

### Phase 4: Integration
- [ ] Wire Discord commands to orchestrator
- [ ] Wire GitHub webhooks to orchestrator
- [ ] Add status reporting
- [ ] Implement shipping logic

### Phase 5: Testing & Deployment
- [ ] Unit tests for services
- [ ] Integration tests for handlers
- [ ] Deploy to AWS
- [ ] Configure production webhooks

## Development Notes

- All handlers are Lambda-compatible (sync or async as needed)
- DynamoDB stores run state, plans, and execution history
- LangGraph manages complex multi-step workflows
- Discord interactions use follow-up messages for long operations
- GitHub API uses PyGithub for simplified interactions

## Troubleshooting

- Check CloudWatch logs for Lambda execution details
- Verify IAM permissions for DynamoDB access
- Ensure webhook secrets are configured correctly
- Test handlers locally with `sam local invoke`

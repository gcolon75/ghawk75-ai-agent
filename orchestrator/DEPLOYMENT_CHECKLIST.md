# Deployment Checklist

Use this checklist when deploying the orchestrator to AWS.

## Pre-Deployment

### 1. Code Quality ✓
- [ ] All tests pass locally (`make test`)
- [ ] Code is linted (`make lint`)
- [ ] Code is formatted (`make format`)
- [ ] Type checks pass (`make type-check`)
- [ ] CI pipeline is green

### 2. Configuration ✓
- [ ] `samconfig.toml` created from `samconfig.toml.example`
- [ ] All environment variables configured
- [ ] Secrets stored securely (not in code)
- [ ] Correct AWS region specified
- [ ] Stack name follows naming convention

### 3. Secrets Management ✓
- [ ] Discord bot token obtained from Discord Developer Portal
- [ ] Discord public key obtained for signature verification
- [ ] GitHub personal access token created with appropriate scopes
- [ ] GitHub webhook secret generated (use strong random value)
- [ ] Secrets never committed to repository

### 4. AWS Prerequisites ✓
- [ ] AWS CLI installed and configured
- [ ] AWS SAM CLI installed
- [ ] Appropriate IAM permissions for deployment
- [ ] Target AWS account/region confirmed

## Deployment Steps

### Development Environment

```bash
# 1. Build the application
make build

# 2. Deploy to dev
make deploy-dev

# 3. Note the output URLs
# - DiscordWebhookUrl (path: /discord)
# - GitHubWebhookUrl (path: /github/webhook)
# - RunStoreTableName (format: valine-orchestrator-runs-${Stage})
```

### Production Environment

```bash
# 1. Ensure all tests pass
make test

# 2. Build the application
make build

# 3. Deploy to production (with confirmation)
make deploy-prod

# 4. Save output values
```

## Post-Deployment

### 1. Verify Deployment ✓
- [ ] CloudFormation stack created successfully
- [ ] All Lambda functions deployed
- [ ] DynamoDB table created
- [ ] API Gateway endpoints available

### 2. Configure Discord Bot ✓
- [ ] Go to Discord Developer Portal
- [ ] Navigate to your application
- [ ] Set Interactions Endpoint URL to `DiscordWebhookUrl`
- [ ] Register slash commands:
  ```bash
  # Use register_discord_commands.sh if available
  # Or register via Discord Developer Portal
  ```
- [ ] Test with `/plan test task` command

### 3. Configure GitHub Webhooks ✓
- [ ] Go to repository Settings → Webhooks
- [ ] Add new webhook
- [ ] Set Payload URL to `GitHubWebhookUrl` (must end with `/github/webhook`)
- [ ] Set Content type to `application/json`
- [ ] Set Secret to your `GITHUB_WEBHOOK_SECRET`
- [ ] Select events:
  - [ ] Pull requests
  - [ ] Issue comments
  - [ ] Pushes
- [ ] Ensure webhook is active

### 4. Test Functionality ✓

#### Test Discord Commands
```bash
# In Discord, run:
/plan Create a test task
/status
/approve <run_id>
/ship <run_id>
```

#### Test GitHub Webhooks
- Create a test PR
- Add a comment to an issue
- Push to a branch
- Check CloudWatch logs for webhook events

### 5. Monitor and Verify ✓
- [ ] Check CloudWatch logs for errors
- [ ] Verify DynamoDB table has data
- [ ] Test signature verification (try invalid signatures)
- [ ] Monitor Lambda metrics (invocations, errors, duration)

## Monitoring Setup

### CloudWatch Alarms

Set up alarms for:
- [ ] Lambda errors > 5 in 5 minutes
- [ ] Lambda throttles > 0
- [ ] DynamoDB throttles > 0
- [ ] API Gateway 5xx errors > 5 in 5 minutes

### Log Insights Queries

```sql
-- Find all errors
fields @timestamp, @message
| filter @message like /ERROR/
| sort @timestamp desc
| limit 100

-- Find slow requests
fields @timestamp, @duration
| filter @duration > 10000
| sort @duration desc
| limit 20

-- Track run creation
fields @timestamp, @message
| filter @message like /Created run/
| stats count() by bin(5m)
```

## Rollback Procedure

If issues arise:

```bash
# 1. Identify the previous stack version in CloudFormation
# 2. Rollback using AWS Console or CLI

aws cloudformation rollback-stack \
  --stack-name project-valine-orchestrator-prod

# 3. Verify rollback succeeded
# 4. Investigate and fix issues
# 5. Redeploy when ready
```

## Security Checklist

- [ ] No secrets in code or config files
- [ ] Signature verification enabled for Discord
- [ ] Signature verification enabled for GitHub
- [ ] IAM policies follow least privilege
- [ ] Lambda functions in VPC (if required)
- [ ] CloudWatch logs encrypted
- [ ] DynamoDB encryption at rest enabled

## Performance Tuning

After initial deployment, monitor and adjust:

### Lambda Configuration
- [ ] Memory: Adjust based on actual usage (default 512 MB)
- [ ] Timeout: Adjust based on actual execution time (default 300s)
- [ ] Concurrency: Set reserved concurrency if needed

### DynamoDB
- [ ] Review read/write patterns
- [ ] Adjust billing mode if needed (on-demand vs provisioned)
- [ ] Consider adding GSIs for common queries

### API Gateway
- [ ] Enable throttling limits
- [ ] Configure usage plans if needed
- [ ] Enable caching for read-heavy endpoints

## Troubleshooting

### Lambda Invocation Errors

```bash
# View recent logs
aws logs tail /aws/lambda/DiscordHandlerFunction --follow

# Search for errors
aws logs filter-pattern "/aws/lambda/DiscordHandlerFunction" "ERROR"
```

### DynamoDB Access Issues

```bash
# Check table status (table name format: valine-orchestrator-runs-${Stage})
aws dynamodb describe-table --table-name valine-orchestrator-runs-dev

# Verify IAM permissions
aws iam get-role-policy --role-name <lambda-role> --policy-name <policy>
```

### Discord Webhook Issues

- Verify public key matches Discord Developer Portal
- Check signature verification logs
- Test with Discord's webhook tester

### GitHub Webhook Issues

- Verify webhook secret matches configuration
- Check recent webhook deliveries in GitHub
- Review signature verification logs

## Documentation

After deployment, update:

- [ ] Team documentation with endpoint URLs
- [ ] Runbook with common operations
- [ ] On-call procedures
- [ ] Architecture diagrams (if applicable)

## Sign-Off

Deployment completed by: _________________

Date: _________________

Environment: [ ] Dev [ ] Staging [ ] Production

Verified by: _________________

Issues encountered: _________________

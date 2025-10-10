# Testing Guide

This guide covers testing practices for the Project-Valine Orchestrator.

## Test Structure

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── services/                # Service layer tests
│   ├── test_github.py       # GitHub API service tests
│   ├── test_discord.py      # Discord service tests
│   └── test_run_store.py    # DynamoDB persistence tests
├── handlers/                # Lambda handler tests
│   ├── test_discord_handler.py
│   └── test_github_webhook.py
└── orchestrator/            # Workflow orchestration tests
    └── test_graph.py
```

## Running Tests

### Run All Tests
```bash
make test
# Or
pytest tests/ -v
```

### Run Specific Test File
```bash
pytest tests/services/test_run_store.py -v
```

### Run Specific Test
```bash
pytest tests/services/test_run_store.py::test_create_run -v
```

### Run with Coverage
```bash
pytest tests/ --cov=app --cov-report=html
# Open htmlcov/index.html in browser to view coverage
```

### Run Only Unit Tests
```bash
pytest tests/ -m unit
```

## Writing Tests

### Test Naming Convention

- Test files: `test_<module>.py`
- Test functions: `test_<function>_<scenario>`
- Test classes: `Test<ClassName>`

Example:
```python
def test_create_run_success():
    """Test successful run creation."""
    pass

def test_create_run_no_table():
    """Test run creation with no table configured."""
    pass
```

### Using Fixtures

Common fixtures are defined in `conftest.py`:

```python
def test_example(dynamodb_table, sample_run_data):
    """Test using fixtures."""
    store = RunStore("test-runs")
    # Test implementation
```

Available fixtures:
- `aws_credentials`: Mock AWS credentials
- `dynamodb_table`: Mock DynamoDB table
- `sample_run_data`: Sample run data dictionary
- `sample_discord_interaction`: Sample Discord event
- `sample_github_webhook`: Sample GitHub webhook event

### Mocking External Services

#### DynamoDB with moto

```python
from moto import mock_aws

@mock_aws
def test_with_dynamodb(aws_credentials):
    """Test with mocked DynamoDB."""
    # Mock environment variable
    with patch.dict(os.environ, {"RUN_TABLE_NAME": "test-runs"}):
        store = RunStore("test-runs")
        # Test implementation
```

#### GitHub API

```python
from unittest.mock import Mock, patch

def test_github_api():
    """Test GitHub API calls."""
    with patch('services.github.Github') as mock_github:
        mock_client = Mock()
        mock_github.return_value = mock_client
        # Test implementation
```

#### Discord API

```python
def test_discord_service():
    """Test Discord service."""
    service = DiscordService("")  # Empty token
    # Test implementation
```

## Test Categories

### Unit Tests

Test individual functions and classes in isolation:

```python
@pytest.mark.unit
def test_generate_run_id():
    """Test run ID generation."""
    store = RunStore("test-runs")
    run_id = store.generate_run_id()
    assert run_id.startswith("run-")
```

### Integration Tests

Test components working together (mark for future use):

```python
@pytest.mark.integration
def test_full_workflow():
    """Test complete orchestration workflow."""
    # Implementation
```

## Coverage Goals

- **Overall**: 80%+ code coverage
- **Services**: 90%+ (business logic)
- **Handlers**: 70%+ (I/O operations)
- **Utils**: 100% (pure functions)

### View Coverage Report

```bash
# Terminal report
pytest tests/ --cov=app --cov-report=term-missing

# HTML report
pytest tests/ --cov=app --cov-report=html
open htmlcov/index.html  # macOS/Linux
start htmlcov/index.html # Windows
```

## Continuous Integration

Tests run automatically on:
- Every push to `main` branch
- Every pull request
- Python 3.11 and 3.12

See `.github/workflows/lint-test.yml` for CI configuration.

## Test Best Practices

### 1. Keep Tests Simple and Focused

```python
# Good: Tests one thing
def test_create_run_success():
    store = RunStore("test-runs")
    run_id = store.create_run("Test task")
    assert run_id.startswith("run-")

# Bad: Tests multiple things
def test_run_operations():
    store = RunStore("test-runs")
    run_id = store.create_run("Test")
    store.update_run(run_id, status="approved")
    store.delete_run(run_id)
```

### 2. Use Descriptive Test Names

```python
# Good
def test_update_run_with_invalid_status_returns_false():
    pass

# Bad
def test_update():
    pass
```

### 3. Arrange-Act-Assert Pattern

```python
def test_create_run():
    # Arrange
    store = RunStore("test-runs")
    description = "Test task"
    
    # Act
    run_id = store.create_run(description)
    
    # Assert
    assert run_id is not None
    assert run_id.startswith("run-")
```

### 4. Mock External Dependencies

```python
# Always mock external services
with patch('boto3.resource') as mock_boto:
    # Test implementation
```

### 5. Test Edge Cases

```python
def test_create_run_empty_description():
    """Test with empty description."""
    pass

def test_create_run_very_long_description():
    """Test with description > 1000 chars."""
    pass
```

## Debugging Tests

### Run with Debug Output

```bash
pytest tests/ -v -s  # -s shows print statements
```

### Run with PDB

```bash
pytest tests/ --pdb  # Drop into debugger on failure
```

### Run Specific Test with Debug

```python
import pytest

def test_example():
    result = some_function()
    pytest.set_trace()  # Drop into debugger here
    assert result == expected
```

## Common Issues

### Issue: `NoRegionError`

**Solution**: Set AWS region in environment:
```python
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"
```

### Issue: Tests pass locally but fail in CI

**Solution**: Check for:
- Hard-coded file paths
- Environment-specific dependencies
- Time-zone dependent tests
- Network dependencies

### Issue: Slow tests

**Solution**:
- Mock external services
- Use `@pytest.mark.slow` for long tests
- Run unit tests separately: `pytest -m "not slow"`

## Resources

- [pytest documentation](https://docs.pytest.org/)
- [moto documentation](https://docs.getmoto.org/)
- [unittest.mock documentation](https://docs.python.org/3/library/unittest.mock.html)

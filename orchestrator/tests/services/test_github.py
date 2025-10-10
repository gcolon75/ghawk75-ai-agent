"""Tests for github service."""

import pytest
from unittest.mock import Mock, patch
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../app"))

from services.github import GitHubService


@pytest.mark.unit
def test_github_service_init_no_token():
    """Test GitHubService initialization without token."""
    service = GitHubService("")
    assert service.token == ""
    assert service.client is None


@pytest.mark.unit
def test_github_service_init_with_token():
    """Test GitHubService initialization with token."""
    with patch("services.github.Github") as mock_github:
        service = GitHubService("test_token")
        assert service.token == "test_token"
        assert service.timeout == 10
        mock_github.assert_called_once_with("test_token", timeout=10)


@pytest.mark.unit
def test_github_service_init_with_custom_timeout():
    """Test GitHubService initialization with custom timeout."""
    with patch("services.github.Github") as mock_github:
        service = GitHubService("test_token", timeout=30)
        assert service.token == "test_token"
        assert service.timeout == 30
        mock_github.assert_called_once_with("test_token", timeout=30)


@pytest.mark.unit
def test_create_pull_request_no_client():
    """Test creating PR without GitHub client."""
    service = GitHubService("")

    result = service.create_pull_request(
        repo_name="test/repo",
        title="Test PR",
        body="Test body",
        head_branch="feature",
        base_branch="main",
    )

    assert result is None


@pytest.mark.unit
def test_create_pull_request_success():
    """Test successful PR creation."""
    with patch("services.github.Github") as mock_github:
        # Setup mocks
        mock_pr = Mock()
        mock_pr.number = 123
        mock_pr.html_url = "https://github.com/test/repo/pull/123"
        mock_pr.title = "Test PR"

        mock_repo = Mock()
        mock_repo.create_pull.return_value = mock_pr

        mock_client = Mock()
        mock_client.get_repo.return_value = mock_repo
        mock_github.return_value = mock_client

        service = GitHubService("test_token")

        result = service.create_pull_request(
            repo_name="test/repo",
            title="Test PR",
            body="Test body",
            head_branch="feature",
            base_branch="main",
        )

        assert result is not None
        assert result["number"] == 123
        assert result["url"] == "https://github.com/test/repo/pull/123"


@pytest.mark.unit
def test_add_comment_no_client():
    """Test adding comment without GitHub client."""
    service = GitHubService("")

    result = service.add_comment(
        repo_name="test/repo", pr_number=1, comment="Test comment"
    )

    assert result is False


@pytest.mark.unit
def test_get_pull_request_no_client():
    """Test getting PR without GitHub client."""
    service = GitHubService("")

    result = service.get_pull_request(repo_name="test/repo", pr_number=1)

    assert result is None


@pytest.mark.unit
def test_create_branch_no_client():
    """Test creating branch without GitHub client."""
    service = GitHubService("")

    result = service.create_branch(
        repo_name="test/repo", branch_name="feature", source_branch="main"
    )

    assert result is False


@pytest.mark.unit
def test_create_branch_success():
    """Test successful branch creation."""
    with patch("services.github.Github") as mock_github:
        # Setup mocks
        mock_ref = Mock()
        mock_ref.object.sha = "abc123"

        mock_repo = Mock()
        mock_repo.get_git_ref.return_value = mock_ref
        mock_repo.create_git_ref.return_value = Mock()

        mock_client = Mock()
        mock_client.get_repo.return_value = mock_repo
        mock_github.return_value = mock_client

        service = GitHubService("test_token")

        result = service.create_branch(
            repo_name="test/repo", branch_name="feature", source_branch="main"
        )

        assert result is True
        mock_repo.create_git_ref.assert_called_once()


@pytest.mark.unit
def test_merge_pull_request_no_client():
    """Test merging PR without GitHub client."""
    service = GitHubService("")

    result = service.merge_pull_request(repo_name="test/repo", pr_number=1)

    assert result is False

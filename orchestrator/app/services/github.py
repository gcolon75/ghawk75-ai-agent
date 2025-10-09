"""
GitHub service for Project-Valine Orchestrator.

Provides high-level abstractions for GitHub operations.
"""
import logging
from typing import Any, Dict, List, Optional
from github import Github, GithubException

logger = logging.getLogger(__name__)


class GitHubService:
    """
    Service for interacting with GitHub API.
    
    Handles PR creation, status updates, comments, and other GitHub operations.
    """
    
    def __init__(self, token: str):
        """
        Initialize GitHub service.
        
        Args:
            token: GitHub personal access token
        """
        self.token = token
        self.client = Github(token) if token else None
        logger.info("Initialized GitHubService")
    
    def create_pull_request(
        self,
        repo_name: str,
        title: str,
        body: str,
        head_branch: str,
        base_branch: str = "main"
    ) -> Optional[Dict[str, Any]]:
        """
        Create a new pull request.
        
        Args:
            repo_name: Full repository name (owner/repo)
            title: PR title
            body: PR description
            head_branch: Source branch
            base_branch: Target branch (default: main)
            
        Returns:
            PR information dict or None on failure
        """
        if not self.client:
            logger.error("GitHub client not initialized")
            return None
        
        try:
            repo = self.client.get_repo(repo_name)
            pr = repo.create_pull(
                title=title,
                body=body,
                head=head_branch,
                base=base_branch
            )
            
            logger.info(f"Created PR #{pr.number} in {repo_name}")
            
            return {
                "number": pr.number,
                "url": pr.html_url,
                "title": pr.title,
                "state": pr.state
            }
            
        except GithubException as e:
            logger.error(f"Failed to create PR: {str(e)}")
            return None
    
    def add_comment(self, repo_name: str, pr_number: int, comment: str) -> bool:
        """
        Add comment to a pull request.
        
        Args:
            repo_name: Full repository name (owner/repo)
            pr_number: PR number
            comment: Comment text
            
        Returns:
            True on success, False on failure
        """
        if not self.client:
            logger.error("GitHub client not initialized")
            return False
        
        try:
            repo = self.client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            pr.create_issue_comment(comment)
            
            logger.info(f"Added comment to PR #{pr_number} in {repo_name}")
            return True
            
        except GithubException as e:
            logger.error(f"Failed to add comment: {str(e)}")
            return False
    
    def get_pull_request(
        self,
        repo_name: str,
        pr_number: int
    ) -> Optional[Dict[str, Any]]:
        """
        Get pull request information.
        
        Args:
            repo_name: Full repository name (owner/repo)
            pr_number: PR number
            
        Returns:
            PR information dict or None on failure
        """
        if not self.client:
            logger.error("GitHub client not initialized")
            return None
        
        try:
            repo = self.client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            
            return {
                "number": pr.number,
                "title": pr.title,
                "body": pr.body,
                "state": pr.state,
                "merged": pr.merged,
                "url": pr.html_url,
                "head_branch": pr.head.ref,
                "base_branch": pr.base.ref
            }
            
        except GithubException as e:
            logger.error(f"Failed to get PR: {str(e)}")
            return None
    
    def merge_pull_request(
        self,
        repo_name: str,
        pr_number: int,
        merge_method: str = "squash"
    ) -> bool:
        """
        Merge a pull request.
        
        Args:
            repo_name: Full repository name (owner/repo)
            pr_number: PR number
            merge_method: Merge method (merge, squash, rebase)
            
        Returns:
            True on success, False on failure
        """
        if not self.client:
            logger.error("GitHub client not initialized")
            return False
        
        try:
            repo = self.client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            pr.merge(merge_method=merge_method)
            
            logger.info(f"Merged PR #{pr_number} in {repo_name}")
            return True
            
        except GithubException as e:
            logger.error(f"Failed to merge PR: {str(e)}")
            return False
    
    def create_branch(
        self,
        repo_name: str,
        branch_name: str,
        source_branch: str = "main"
    ) -> bool:
        """
        Create a new branch.
        
        Args:
            repo_name: Full repository name (owner/repo)
            branch_name: New branch name
            source_branch: Source branch to branch from
            
        Returns:
            True on success, False on failure
        """
        if not self.client:
            logger.error("GitHub client not initialized")
            return False
        
        try:
            repo = self.client.get_repo(repo_name)
            source_ref = repo.get_git_ref(f"heads/{source_branch}")
            repo.create_git_ref(
                ref=f"refs/heads/{branch_name}",
                sha=source_ref.object.sha
            )
            
            logger.info(f"Created branch {branch_name} in {repo_name}")
            return True
            
        except GithubException as e:
            logger.error(f"Failed to create branch: {str(e)}")
            return False
    
    def get_repository_info(self, repo_name: str) -> Optional[Dict[str, Any]]:
        """
        Get repository information.
        
        Args:
            repo_name: Full repository name (owner/repo)
            
        Returns:
            Repository information dict or None on failure
        """
        if not self.client:
            logger.error("GitHub client not initialized")
            return None
        
        try:
            repo = self.client.get_repo(repo_name)
            
            return {
                "name": repo.name,
                "full_name": repo.full_name,
                "description": repo.description,
                "url": repo.html_url,
                "default_branch": repo.default_branch,
                "private": repo.private
            }
            
        except GithubException as e:
            logger.error(f"Failed to get repository info: {str(e)}")
            return None

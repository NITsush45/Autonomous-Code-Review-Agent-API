import requests
import logging
import base64
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

def fetch_pr_details(repo_url: str, pr_number: int, github_token: Optional[str] = None) -> Dict[str, Any]:
    """Fetch PR details from GitHub API"""
    try:
        # Extract owner and repo from URL
        parts = repo_url.rstrip('/').split('/')
        owner, repo = parts[-2], parts[-1]
        
        # Build API URL
        api_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
        
        # Prepare headers
        headers = {"Accept": "application/vnd.github.v3+json"}
        if github_token:
            headers["Authorization"] = f"token {github_token}"
        
        # Make request
        response = requests.get(api_url, headers=headers)
        response.raise_for_status()
        
        pr_data = response.json()
        return {
            "title": pr_data.get("title", ""),
            "description": pr_data.get("body", ""),
            "state": pr_data.get("state", ""),
            "created_at": pr_data.get("created_at", ""),
            "updated_at": pr_data.get("updated_at", ""),
            "owner": owner,
            "repo": repo,
            "base_sha": pr_data.get("base", {}).get("sha", ""),
            "head_sha": pr_data.get("head", {}).get("sha", "")
        }
        
    except Exception as e:
        logger.error(f"Failed to fetch PR details: {str(e)}")
        raise

def get_pr_diff(repo_url: str, pr_number: int, github_token: Optional[str] = None) -> str:
    """Get the diff for a PR from GitHub"""
    try:
        # Extract owner and repo from URL
        parts = repo_url.rstrip('/').split('/')
        owner, repo = parts[-2], parts[-1]
        
        # Build API URL
        api_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
        
        # Prepare headers
        headers = {"Accept": "application/vnd.github.v3.diff"}
        if github_token:
            headers["Authorization"] = f"token {github_token}"
        
        # Make request
        response = requests.get(api_url, headers=headers)
        response.raise_for_status()
        
        return response.text
        
    except Exception as e:
        logger.error(f"Failed to fetch PR diff: {str(e)}")
        raise

def get_pr_files(repo_url: str, pr_number: int, github_token: Optional[str] = None) -> List[str]:
    """Get the list of files changed in a PR from GitHub API"""
    try:
        # Extract owner and repo from URL
        parts = repo_url.rstrip('/').split('/')
        owner, repo = parts[-2], parts[-1]
        
        # Build API URL
        api_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"
        
        # Prepare headers
        headers = {"Accept": "application/vnd.github.v3+json"}
        if github_token:
            headers["Authorization"] = f"token {github_token}"
        
        # Make request
        response = requests.get(api_url, headers=headers)
        response.raise_for_status()
        
        files_data = response.json()
        # Return the list of file paths that were changed in the PR
        return [file_data['filename'] for file_data in files_data]
        
    except Exception as e:
        logger.error(f"Failed to fetch PR files: {str(e)}")
        raise

def get_file_content(repo_url: str, file_path: str, github_token: Optional[str] = None, 
                    ref: Optional[str] = None) -> str:
    """Get the content of a file from GitHub"""
    try:
        # Extract owner and repo from URL
        parts = repo_url.rstrip('/').split('/')
        owner, repo = parts[-2], parts[-1]
        
        # Build API URL
        api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{file_path}"
        
        # Add ref (branch/tag/commit) if provided
        params = {}
        if ref:
            params['ref'] = ref
        
        # Prepare headers
        headers = {"Accept": "application/vnd.github.v3+json"}
        if github_token:
            headers["Authorization"] = f"token {github_token}"
        
        # Make request
        response = requests.get(api_url, headers=headers, params=params)
        response.raise_for_status()
        
        file_data = response.json()
        # Handle both API response formats
        if "content" in file_data:
            return base64.b64decode(file_data["content"]).decode("utf-8")
        else:
            return file_data.get("content", "")
        
    except Exception as e:
        logger.error(f"Failed to fetch file content: {str(e)}")
        raise

def get_commit_files(repo_url: str, commit_sha: str, github_token: Optional[str] = None) -> List[str]:
    """Get the list of files changed in a specific commit"""
    try:
        # Extract owner and repo from URL
        parts = repo_url.rstrip('/').split('/')
        owner, repo = parts[-2], parts[-1]
        
        # Build API URL
        api_url = f"https://api.github.com/repos/{owner}/{repo}/commits/{commit_sha}"
        
        # Prepare headers
        headers = {"Accept": "application/vnd.github.v3+json"}
        if github_token:
            headers["Authorization"] = f"token {github_token}"
        
        # Make request
        response = requests.get(api_url, headers=headers)
        response.raise_for_status()
        
        commit_data = response.json()
        # Return the list of file paths that were changed in the commit
        return [file['filename'] for file in commit_data.get('files', [])]
        
    except Exception as e:
        logger.error(f"Failed to fetch commit files: {str(e)}")
        raise
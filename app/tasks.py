# app/tasks.py
from celery import current_task
from app.celery_app import celery_app
from app.agents.pr_agent import analyze_pull_request
from app.utils.github import fetch_pr_details, get_pr_diff
from app.utils.cache import cache_result
import logging

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, max_retries=3)
@cache_result(expire=3600)  # Cache results for 1 hour
def analyze_pr_task(self, repo_url: str, pr_number: int, github_token: str = None):
    """Celery task to analyze a GitHub pull request"""
    try:
        # Update task state
        current_task.update_state(
            state='PROCESSING',
            meta={'message': 'Fetching PR details from GitHub'}
        )
        
        # Fetch PR details from GitHub
        pr_details = fetch_pr_details(repo_url, pr_number, github_token)
        pr_diff = get_pr_diff(repo_url, pr_number, github_token)
        
        # Update task state
        current_task.update_state(
            state='PROCESSING',
            meta={'message': 'Analyzing code with AI agent'}
        )
        
        # Analyze PR with AI agent
        analysis_results = analyze_pull_request(pr_details, pr_diff)
        
        return {
            "task_id": self.request.id,
            "status": "COMPLETED",
            "results": analysis_results
        }
        
    except Exception as e:
        logger.error(f"Task failed: {str(e)}")
        self.retry(countdown=30, exc=e)
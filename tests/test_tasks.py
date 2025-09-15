import pytest
from app.tasks import analyze_pr_task
from unittest.mock import patch, MagicMock

def test_analyze_pr_task_success():
    with patch('app.tasks.fetch_pr_details') as mock_fetch, \
         patch('app.tasks.get_pr_diff') as mock_diff, \
         patch('app.tasks.analyze_pull_request') as mock_analyze:
        
        mock_fetch.return_value = {"title": "Test PR", "description": "Test description"}
        mock_diff.return_value = "diff --git a/file.txt b/file.txt"
        mock_analyze.return_value = {"files": [], "summary": {"total_files": 0, "total_issues": 0, "critical_issues": 0}}
        
        result = analyze_pr_task("https://github.com/test/repo", 1, "test-token")
        
        assert result["status"] == "COMPLETED"
        assert "task_id" in result

def test_analyze_pr_task_retry():
    with patch('app.tasks.fetch_pr_details') as mock_fetch:
        mock_fetch.side_effect = Exception("Test error")
        
        # Test that the task raises an exception (which will trigger retry)
        with pytest.raises(Exception):
            analyze_pr_task("https://github.com/test/repo", 1, "test-token")
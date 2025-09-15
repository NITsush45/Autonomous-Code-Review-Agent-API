import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.celery_app import celery_app
from unittest.mock import patch, MagicMock

client = TestClient(app)

@pytest.fixture
def mock_celery():
    with patch('app.api.endpoints.analyze_pr_task.delay') as mock:
        yield mock

def test_analyze_pr_endpoint(mock_celery):
    mock_celery.return_value.id = 'test-task-id'
    
    response = client.post("/api/v1/analyze-pr", json={
        "repo_url": "https://github.com/test/repo",
        "pr_number": 1,
        "github_token": "test-token"
    })
    
    assert response.status_code == 202
    assert response.json()["task_id"] == "test-task-id"

def test_get_task_status():
    with patch('app.api.endpoints.AsyncResult') as mock_async:
        mock_result = MagicMock()
        mock_result.status = "PENDING"
        mock_result.successful.return_value = False
        mock_async.return_value = mock_result
        
        response = client.get("/api/v1/status/test-task-id")
        
        assert response.status_code == 200
        assert response.json()["status"] == "PENDING"

def test_get_task_results_not_ready():
    with patch('app.api.endpoints.AsyncResult') as mock_async:
        mock_result = MagicMock()
        mock_result.ready.return_value = False
        mock_async.return_value = mock_result
        
        response = client.get("/api/v1/results/test-task-id")
        
        assert response.status_code == 404

def test_get_task_results_failed():
    with patch('app.api.endpoints.AsyncResult') as mock_async:
        mock_result = MagicMock()
        mock_result.ready.return_value = True
        mock_result.failed.return_value = True
        mock_async.return_value = mock_result
        
        response = client.get("/api/v1/results/test-task-id")
        
        assert response.status_code == 500
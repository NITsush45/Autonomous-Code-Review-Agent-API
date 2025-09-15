from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from celery.result import AsyncResult
from app.tasks import analyze_pr_task
from app.models.schemas import (
    PRAnalysisRequest, 
    PRAnalysisResponse, 
    TaskStatus, 
    AnalysisResult
)
from app.config import settings

router = APIRouter()

def get_status_message(status: str) -> str:
    """Get a user-friendly message for each status"""
    messages = {
        "PENDING": "Task is waiting to be processed",
        "PROCESSING": "Task is currently being processed",
        "COMPLETED": "Task completed successfully",
        "FAILED": "Task failed during execution"
    }
    return messages.get(status, "Unknown status")

@router.post("/analyze-pr", response_model=PRAnalysisResponse, status_code=202)
async def analyze_pr(request: PRAnalysisRequest, background_tasks: BackgroundTasks):
    """Submit a GitHub PR for analysis"""
    try:
        # Submit task to Celery
        task = analyze_pr_task.delay(
            repo_url=request.repo_url,
            pr_number=request.pr_number,
            github_token=request.github_token or settings.GITHUB_TOKEN
        )
        return PRAnalysisResponse(
            task_id=task.id,
            status=TaskStatus.PENDING,
            message="PR analysis task submitted successfully"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit task: {str(e)}")

@router.get("/status/{task_id}", response_model=PRAnalysisResponse)
async def get_task_status(task_id: str):
    """Get the status of a analysis task"""
    task_result = AsyncResult(task_id)
    
    return PRAnalysisResponse(
        task_id=task_id,
        status=task_result.status,
        result=task_result.result if task_result.successful() else None,
        message=get_status_message(task_result.status)
    )

@router.get("/results/{task_id}", response_model=AnalysisResult)
async def get_task_results(task_id: str):
    """Get the results of a completed analysis task"""
    task_result = AsyncResult(task_id)
    
    if not task_result.ready():
        raise HTTPException(status_code=404, detail="Task not completed yet")
    
    if task_result.failed():
        raise HTTPException(status_code=500, detail="Task failed during execution")
    
    return task_result.result
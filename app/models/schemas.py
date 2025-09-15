from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from enum import Enum

class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class PRAnalysisRequest(BaseModel):
    repo_url: str = Field(..., description="URL of the GitHub repository")
    pr_number: int = Field(..., description="Pull request number")
    github_token: Optional[str] = Field(None, description="GitHub access token")

class IssueType(str, Enum):
    STYLE = "style"
    BUG = "bug"
    PERFORMANCE = "performance"
    BEST_PRACTICE = "best_practice"

class Issue(BaseModel):
    type: IssueType
    line: int
    description: str
    suggestion: str

class FileAnalysis(BaseModel):
    name: str
    issues: List[Issue]

class AnalysisSummary(BaseModel):
    total_files: int
    total_issues: int
    critical_issues: int

class AnalysisResult(BaseModel):
    files: List[FileAnalysis]
    summary: AnalysisSummary

class PRAnalysisResponse(BaseModel):
    task_id: str
    status: TaskStatus
    result: Optional[AnalysisResult] = None
    message: str
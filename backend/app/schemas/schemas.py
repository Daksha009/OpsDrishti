"""
Pydantic schemas for API request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ─── Chat Schemas ────────────────────────────────────────────

class ChatRequest(BaseModel):
    """Request to send a chat message."""
    message: str = Field(..., min_length=1, max_length=10000, description="User message")
    session_id: Optional[str] = Field(None, description="Chat session ID (auto-generated if empty)")


class ChatResponse(BaseModel):
    """Response from the chat assistant."""
    response: str
    session_id: str
    message_id: Optional[int] = None


class ChatSessionOut(BaseModel):
    """Chat session summary."""
    session_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0


class ChatMessageOut(BaseModel):
    """Individual chat message."""
    id: int
    role: str
    content: str
    created_at: datetime


# ─── Log Analyzer Schemas ────────────────────────────────────

class LogAnalysisRequest(BaseModel):
    """Request to analyze a build log."""
    log_text: str = Field(..., min_length=1, description="Raw build log text")
    job_name: Optional[str] = Field("unknown", description="Jenkins job name")
    build_number: Optional[int] = Field(None, description="Build number")


class JenkinsLogRequest(BaseModel):
    """Request to fetch and analyze a log from Jenkins."""
    job_name: str
    build_number: int


class AnalysisResult(BaseModel):
    """Structured 7-point analysis result from log analysis."""
    failed_stage: str = Field(..., description="The pipeline stage that failed")
    root_cause: str = Field(..., description="Technical root cause of the failure")
    error_summary: str = Field(..., description="One-line summary of the error")
    suggested_fix: str = Field(..., description="Specific actionable fix")
    related_file: str = Field("N/A", description="File(s) related to this failure")
    severity: str = Field(..., description="CRITICAL, HIGH, MEDIUM, or LOW")
    preventive_measure: str = Field("", description="How to prevent this in the future")
    failure_type: str = Field(..., description="compilation, test, dependency, docker, deployment, infra, config")
    affected_components: List[str] = Field(default_factory=list)
    confidence: float = Field(0.0, ge=0.0, le=1.0, description="Confidence score")



class LogAnalysisResponse(BaseModel):
    """Full response from log analysis."""
    analysis: AnalysisResult
    job_name: str
    build_number: Optional[int] = None
    analyzed_at: datetime


# ─── Generator Schemas ───────────────────────────────────────

class JenkinsfileRequest(BaseModel):
    """Request to generate a Jenkinsfile."""
    project_type: str = Field(..., description="e.g., nodejs, python, java, go")
    build_steps: Optional[str] = Field(None, description="Describe custom build steps")
    deployment_target: Optional[str] = Field("docker", description="docker, kubernetes, ecs, ec2")
    include_tests: bool = Field(True, description="Include testing stage")
    include_linting: bool = Field(True, description="Include linting stage")
    docker_registry: Optional[str] = Field(None, description="Docker registry URL")
    additional_notes: Optional[str] = Field(None, description="Any additional requirements")


class DockerfileRequest(BaseModel):
    """Request to generate a Dockerfile."""
    project_type: str = Field(..., description="e.g., nodejs, python, java, go")
    base_image: Optional[str] = Field(None, description="Custom base image")
    port: Optional[int] = Field(None, description="Port to expose")
    multi_stage: bool = Field(True, description="Use multi-stage build")
    production: bool = Field(True, description="Optimize for production")
    additional_notes: Optional[str] = Field(None, description="Any additional requirements")


class GeneratorResponse(BaseModel):
    """Response with generated config file."""
    config_type: str  # "jenkinsfile" or "dockerfile"
    content: str  # The generated file content
    explanation: str  # Explanation of the generated config
    generated_at: datetime


# ─── Jenkins Schemas ─────────────────────────────────────────

class JenkinsJob(BaseModel):
    """Jenkins job summary."""
    name: str
    url: str
    color: str  # Jenkins color status
    last_build_number: Optional[int] = None
    last_build_status: Optional[str] = None


class JenkinsBuild(BaseModel):
    """Jenkins build info."""
    number: int
    status: str
    duration_ms: int
    timestamp: datetime
    url: str


# ─── Dashboard Schemas ───────────────────────────────────────

class DashboardStats(BaseModel):
    """Dashboard statistics."""
    total_builds: int = 0
    success_count: int = 0
    failure_count: int = 0
    success_rate: float = 0.0
    avg_build_time_seconds: float = 0.0
    active_pipelines: int = 0
    analyses_performed: int = 0


# ─── Health Check ────────────────────────────────────────────

class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "healthy"
    version: str
    environment: str
    demo_mode: bool
    llm_configured: bool
    jenkins_configured: bool

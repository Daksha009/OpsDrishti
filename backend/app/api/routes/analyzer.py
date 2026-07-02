"""
Build log analysis endpoints.
Includes the /analyze-log webhook endpoint for Jenkins post-failure integration.
"""

from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from app.schemas.schemas import (
    LogAnalysisRequest,
    JenkinsLogRequest,
    LogAnalysisResponse,
)
from app.chains.log_analyzer import get_log_analyzer
from app.services.jenkins_service import get_jenkins_service

router = APIRouter(prefix="/analyze", tags=["Analyzer"])


@router.post("/log", response_model=LogAnalysisResponse)
async def analyze_log(request: LogAnalysisRequest):
    """Analyze a pasted build log using AI."""
    try:
        analyzer = get_log_analyzer()
        result = await analyzer.analyze(
            log_text=request.log_text,
            job_name=request.job_name,
            build_number=request.build_number or 0,
        )

        return LogAnalysisResponse(
            analysis=result,
            job_name=request.job_name,
            build_number=request.build_number,
            analyzed_at=datetime.now(),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")


@router.post("/jenkins", response_model=LogAnalysisResponse)
async def analyze_jenkins_build(request: JenkinsLogRequest):
    """Fetch a build log from Jenkins and analyze it."""
    try:
        jenkins = get_jenkins_service()

        # Fetch the console output from Jenkins
        log_text = jenkins.get_console_output(request.job_name, request.build_number)

        if not log_text:
            raise HTTPException(
                status_code=404,
                detail=f"No log found for {request.job_name} #{request.build_number}",
            )

        # Analyze the fetched log
        analyzer = get_log_analyzer()
        result = await analyzer.analyze(
            log_text=log_text,
            job_name=request.job_name,
            build_number=request.build_number,
        )

        return LogAnalysisResponse(
            analysis=result,
            job_name=request.job_name,
            build_number=request.build_number,
            analyzed_at=datetime.now(),
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Jenkins analysis error: {str(e)}")


@router.post("/analyze-log")
async def webhook_analyze_log(
    log: UploadFile = File(None),
    log_text: str = Form(None),
    job_name: str = Form("unknown"),
    build_number: int = Form(0),
):
    """
    Webhook endpoint for Jenkins post-failure integration.

    Usage in Jenkinsfile:
        post {
            failure {
                sh 'curl -X POST http://your-backend/api/analyze/analyze-log -F "log=@jenkins-log.txt" -F "job_name=${JOB_NAME}" -F "build_number=${BUILD_NUMBER}"'
            }
        }

    Accepts either a file upload ('log') or form field ('log_text').
    """
    try:
        # Get log content from file upload or form field
        content = ""
        if log is not None:
            raw = await log.read()
            content = raw.decode("utf-8", errors="replace")
        elif log_text:
            content = log_text
        else:
            raise HTTPException(
                status_code=400,
                detail="Provide either a 'log' file upload or 'log_text' form field",
            )

        analyzer = get_log_analyzer()
        result = await analyzer.analyze(
            log_text=content,
            job_name=job_name,
            build_number=build_number,
        )

        return LogAnalysisResponse(
            analysis=result,
            job_name=job_name,
            build_number=build_number,
            analyzed_at=datetime.now(),
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Webhook analysis error: {str(e)}")


@router.get("/demo-log")
async def get_demo_log():
    """Get a sample build log for testing the analyzer."""
    jenkins = get_jenkins_service()
    return {
        "failure_log": jenkins.get_console_output("backend-api", 42),
        "success_log": jenkins.get_console_output("frontend-app", 43),
    }

"""
Jenkins integration API endpoints.
Includes system status, all-builds aggregation, and pipeline stage data.
"""

from fastapi import APIRouter, HTTPException
from app.services.jenkins_service import get_jenkins_service
from app.schemas.schemas import DashboardStats

router = APIRouter(prefix="/jenkins", tags=["Jenkins"])


@router.get("/jobs")
async def list_jobs():
    """List all Jenkins jobs."""
    try:
        jenkins = get_jenkins_service()
        jobs = jenkins.get_jobs()
        return {"jobs": jobs, "demo_mode": jenkins.is_demo_mode}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Jenkins error: {str(e)}")


@router.get("/jobs/{job_name}/builds")
async def get_builds(job_name: str, limit: int = 10):
    """Get build history for a specific job."""
    try:
        jenkins = get_jenkins_service()
        builds = jenkins.get_builds(job_name, limit)
        return {"job_name": job_name, "builds": builds, "demo_mode": jenkins.is_demo_mode}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Jenkins error: {str(e)}")


@router.get("/jobs/{job_name}/builds/{build_number}/log")
async def get_build_log(job_name: str, build_number: int):
    """Get console output for a specific build."""
    try:
        jenkins = get_jenkins_service()
        log = jenkins.get_console_output(job_name, build_number)
        return {
            "job_name": job_name,
            "build_number": build_number,
            "log": log,
            "demo_mode": jenkins.is_demo_mode,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Jenkins error: {str(e)}")


@router.post("/jobs/{job_name}/build")
async def trigger_build(job_name: str):
    """Trigger a new build for a job."""
    try:
        jenkins = get_jenkins_service()
        queue_id = jenkins.trigger_build(job_name)
        return {
            "message": f"Build triggered for {job_name}",
            "queue_id": queue_id,
            "demo_mode": jenkins.is_demo_mode,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Jenkins error: {str(e)}")


@router.get("/status")
async def get_system_status():
    """
    Get real-time connectivity status for Jenkins, Docker daemon, and the API.
    Returns status for each service as 'online', 'offline', or 'warning'.
    """
    jenkins = get_jenkins_service()

    # Jenkins status
    jenkins_status = "online" if not jenkins.is_demo_mode else "offline"
    jenkins_detail = "Connected" if jenkins_status == "online" else "Demo mode"

    # Docker status (check if docker daemon is reachable)
    docker_status = "offline"
    docker_detail = "Not detected"
    try:
        import subprocess
        result = subprocess.run(
            ["docker", "info"], capture_output=True, timeout=5, text=True
        )
        if result.returncode == 0:
            docker_status = "online"
            docker_detail = "Running"
        else:
            docker_status = "warning"
            docker_detail = "Daemon error"
    except FileNotFoundError:
        docker_status = "offline"
        docker_detail = "Not installed"
    except subprocess.TimeoutExpired:
        docker_status = "warning"
        docker_detail = "Timeout"
    except Exception:
        docker_status = "offline"
        docker_detail = "Error"

    return {
        "services": [
            {"name": "Jenkins", "status": jenkins_status, "detail": jenkins_detail},
            {"name": "Docker", "status": docker_status, "detail": docker_detail},
            {"name": "API", "status": "online", "detail": "Healthy"},
        ]
    }


@router.get("/builds/all")
async def get_all_builds(limit: int = 30):
    """
    Get all builds across all jobs, sorted by timestamp (newest first).
    Used by the dashboard for trend charts and activity feeds.
    """
    try:
        jenkins = get_jenkins_service()
        jobs = jenkins.get_jobs()

        all_builds = []
        for job in jobs:
            builds = jenkins.get_builds(job["name"], limit=10)
            for build in builds:
                all_builds.append({
                    **build,
                    "job_name": job["name"],
                })

        # Sort by timestamp descending
        all_builds.sort(key=lambda b: b["timestamp"], reverse=True)
        return {
            "builds": all_builds[:limit],
            "total": len(all_builds),
            "demo_mode": jenkins.is_demo_mode,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Builds error: {str(e)}")


@router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    """Get aggregated dashboard statistics."""
    try:
        jenkins = get_jenkins_service()
        jobs = jenkins.get_jobs()

        total_builds = 0
        success_count = 0
        failure_count = 0
        total_duration = 0

        for job in jobs:
            builds = jenkins.get_builds(job["name"], 10)
            for build in builds:
                total_builds += 1
                if build["status"] == "SUCCESS":
                    success_count += 1
                elif build["status"] in ("FAILURE", "ABORTED"):
                    failure_count += 1
                total_duration += build["duration_ms"]

        avg_duration = (total_duration / total_builds / 1000) if total_builds > 0 else 0
        success_rate = (success_count / total_builds * 100) if total_builds > 0 else 0

        return DashboardStats(
            total_builds=total_builds,
            success_count=success_count,
            failure_count=failure_count,
            success_rate=round(success_rate, 1),
            avg_build_time_seconds=round(avg_duration, 1),
            active_pipelines=len(jobs),
            analyses_performed=0,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dashboard error: {str(e)}")

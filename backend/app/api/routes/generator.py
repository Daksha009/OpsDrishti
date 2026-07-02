"""
Jenkinsfile and Dockerfile generation endpoints.
"""

from datetime import datetime
from fastapi import APIRouter, HTTPException
from app.schemas.schemas import (
    JenkinsfileRequest,
    DockerfileRequest,
    GeneratorResponse,
)
from app.chains.jenkinsfile_gen import get_jenkinsfile_generator
from app.chains.dockerfile_gen import get_dockerfile_generator

router = APIRouter(prefix="/generate", tags=["Generator"])


@router.post("/jenkinsfile", response_model=GeneratorResponse)
async def generate_jenkinsfile(request: JenkinsfileRequest):
    """Generate a Jenkinsfile based on project requirements."""
    try:
        generator = get_jenkinsfile_generator()
        content, explanation = await generator.generate(
            project_type=request.project_type,
            build_steps=request.build_steps,
            deployment_target=request.deployment_target,
            include_tests=request.include_tests,
            include_linting=request.include_linting,
            docker_registry=request.docker_registry,
            additional_notes=request.additional_notes,
        )

        return GeneratorResponse(
            config_type="jenkinsfile",
            content=content,
            explanation=explanation,
            generated_at=datetime.now(),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation error: {str(e)}")


@router.post("/dockerfile", response_model=GeneratorResponse)
async def generate_dockerfile(request: DockerfileRequest):
    """Generate a Dockerfile based on project requirements."""
    try:
        generator = get_dockerfile_generator()
        content, explanation = await generator.generate(
            project_type=request.project_type,
            base_image=request.base_image,
            port=request.port,
            multi_stage=request.multi_stage,
            production=request.production,
            additional_notes=request.additional_notes,
        )

        return GeneratorResponse(
            config_type="dockerfile",
            content=content,
            explanation=explanation,
            generated_at=datetime.now(),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation error: {str(e)}")

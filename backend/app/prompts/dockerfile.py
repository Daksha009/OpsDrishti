"""
Prompt templates for Dockerfile generation.
"""

from langchain_core.prompts import ChatPromptTemplate

DOCKERFILE_SYSTEM = """You are a Docker containerization expert. Generate optimized, \
production-ready Dockerfiles based on user requirements.

Always follow these best practices:
- Use specific image tags (never :latest in production)
- Use multi-stage builds to minimize final image size
- Order layers for optimal caching (dependencies before source code)
- Use .dockerignore patterns (mention if relevant)
- Run as non-root user in production
- Use COPY instead of ADD unless extracting archives
- Minimize the number of layers by combining RUN commands
- Add HEALTHCHECK instruction
- Set proper WORKDIR
- Use ARG and ENV appropriately
- Include security best practices (no secrets in image, minimal packages)

Respond with TWO sections separated by "---EXPLANATION---":
1. The complete Dockerfile content (raw, no markdown fences)
2. After the separator, a brief explanation of each stage/section

IMPORTANT: The Dockerfile should be immediately usable and optimized for production."""

DOCKERFILE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", DOCKERFILE_SYSTEM),
    ("human", """Generate a Dockerfile with the following requirements:

**Project Type:** {project_type}
**Base Image:** {base_image}
**Port:** {port}
**Multi-stage Build:** {multi_stage}
**Production Optimized:** {production}
**Additional Notes:** {additional_notes}

Generate a complete, production-ready Dockerfile."""),
])

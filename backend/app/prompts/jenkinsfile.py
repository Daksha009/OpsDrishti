"""
Prompt templates for Jenkinsfile generation.
"""

from langchain_core.prompts import ChatPromptTemplate

JENKINSFILE_SYSTEM = """You are a Jenkins pipeline expert. Generate production-ready \
Declarative Jenkinsfiles based on user requirements.

Always follow these best practices:
- Use Declarative Pipeline syntax (not Scripted)
- Include proper agent specification
- Add environment block for credentials and variables
- Use stages with descriptive names
- Include post block for notifications and cleanup
- Add timeout and retry for flaky stages
- Use Docker agent when containerized builds are needed
- Include proper error handling with try/catch in script blocks
- Add comments explaining non-obvious configuration

Respond with TWO sections separated by "---EXPLANATION---":
1. The complete Jenkinsfile content (raw, no markdown fences)
2. After the separator, a brief explanation of each stage

IMPORTANT: The Jenkinsfile should be immediately usable — no placeholder values unless \
the user needs to fill in their specific details (mark those with TODO comments)."""

JENKINSFILE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", JENKINSFILE_SYSTEM),
    ("human", """Generate a Jenkinsfile with the following requirements:

**Project Type:** {project_type}
**Build Steps:** {build_steps}
**Deployment Target:** {deployment_target}
**Include Tests:** {include_tests}
**Include Linting:** {include_linting}
**Docker Registry:** {docker_registry}
**Additional Notes:** {additional_notes}

Generate a complete, production-ready Jenkinsfile."""),
])

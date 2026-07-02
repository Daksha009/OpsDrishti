"""
LangChain chain for generating Jenkinsfiles.
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from app.prompts.jenkinsfile import JENKINSFILE_PROMPT
from app.config import get_settings


class JenkinsfileGenerator:
    """Generates Jenkinsfiles using Gemini LLM."""

    def __init__(self):
        settings = get_settings()
        self.llm = ChatGoogleGenerativeAI(
            model=settings.MODEL_NAME,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.4,
            max_output_tokens=4096,
        )
        self.chain = JENKINSFILE_PROMPT | self.llm | StrOutputParser()

    async def generate(
        self,
        project_type: str,
        build_steps: str = "default",
        deployment_target: str = "docker",
        include_tests: bool = True,
        include_linting: bool = True,
        docker_registry: str = "Not specified",
        additional_notes: str = "None",
    ) -> tuple[str, str]:
        """Generate a Jenkinsfile and return (content, explanation)."""
        raw_response = await self.chain.ainvoke({
            "project_type": project_type,
            "build_steps": build_steps or "default",
            "deployment_target": deployment_target or "docker",
            "include_tests": str(include_tests),
            "include_linting": str(include_linting),
            "docker_registry": docker_registry or "Not specified",
            "additional_notes": additional_notes or "None",
        })

        # Split content and explanation
        if "---EXPLANATION---" in raw_response:
            parts = raw_response.split("---EXPLANATION---", 1)
            content = parts[0].strip()
            explanation = parts[1].strip()
        else:
            content = raw_response.strip()
            explanation = "Generated Jenkinsfile based on your requirements."

        # Clean up code fences if present
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:])
        if content.endswith("```"):
            content = content[:-3].strip()

        return content, explanation


# Singleton
_jenkinsfile_gen = None


def get_jenkinsfile_generator() -> JenkinsfileGenerator:
    global _jenkinsfile_gen
    if _jenkinsfile_gen is None:
        _jenkinsfile_gen = JenkinsfileGenerator()
    return _jenkinsfile_gen

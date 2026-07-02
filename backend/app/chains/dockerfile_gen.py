"""
LangChain chain for generating Dockerfiles.
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from app.prompts.dockerfile import DOCKERFILE_PROMPT
from app.config import get_settings


class DockerfileGenerator:
    """Generates Dockerfiles using Gemini LLM."""

    def __init__(self):
        settings = get_settings()
        self.llm = ChatGoogleGenerativeAI(
            model=settings.MODEL_NAME,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.4,
            max_output_tokens=4096,
        )
        self.chain = DOCKERFILE_PROMPT | self.llm | StrOutputParser()

    async def generate(
        self,
        project_type: str,
        base_image: str = "auto-detect",
        port: int = 8080,
        multi_stage: bool = True,
        production: bool = True,
        additional_notes: str = "None",
    ) -> tuple[str, str]:
        """Generate a Dockerfile and return (content, explanation)."""
        raw_response = await self.chain.ainvoke({
            "project_type": project_type,
            "base_image": base_image or "auto-detect based on project type",
            "port": str(port) if port else "auto-detect",
            "multi_stage": str(multi_stage),
            "production": str(production),
            "additional_notes": additional_notes or "None",
        })

        # Split content and explanation
        if "---EXPLANATION---" in raw_response:
            parts = raw_response.split("---EXPLANATION---", 1)
            content = parts[0].strip()
            explanation = parts[1].strip()
        else:
            content = raw_response.strip()
            explanation = "Generated Dockerfile based on your requirements."

        # Clean up code fences if present
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:])
        if content.endswith("```"):
            content = content[:-3].strip()

        return content, explanation


# Singleton
_dockerfile_gen = None


def get_dockerfile_generator() -> DockerfileGenerator:
    global _dockerfile_gen
    if _dockerfile_gen is None:
        _dockerfile_gen = DockerfileGenerator()
    return _dockerfile_gen

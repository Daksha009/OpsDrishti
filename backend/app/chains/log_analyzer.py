"""
LangChain chain for analyzing Jenkins build logs.
Uses Gemini to provide 7-point failure diagnosis.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from app.prompts.log_analysis import LOG_ANALYSIS_PROMPT
from app.config import get_settings
from app.schemas.schemas import AnalysisResult


class LogAnalyzer:
    """Analyzes Jenkins build logs using Gemini LLM."""

    def __init__(self):
        settings = get_settings()
        self.llm = ChatGoogleGenerativeAI(
            model=settings.MODEL_NAME,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.3,  # Lower temperature for more deterministic analysis
            max_output_tokens=2048,
        )
        self.chain = LOG_ANALYSIS_PROMPT | self.llm | StrOutputParser()

    async def analyze(
        self, log_text: str, job_name: str = "unknown", build_number: int = 0
    ) -> AnalysisResult:
        """Analyze a build log and return structured 7-point results."""
        # Truncate very long logs to fit context window
        max_log_length = 15000
        if len(log_text) > max_log_length:
            # Keep first and last portions (errors often at the end)
            half = max_log_length // 2
            log_text = (
                log_text[:half]
                + "\n\n... [LOG TRUNCATED] ...\n\n"
                + log_text[-half:]
            )

        raw_response = await self.chain.ainvoke({
            "log_text": log_text,
            "job_name": job_name,
            "build_number": build_number or "N/A",
        })

        # Parse JSON response from LLM
        try:
            # Clean up response -- strip markdown code fences if present
            cleaned = raw_response.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()

            data = json.loads(cleaned)

            # Map suggested_fix to string if it came as a list
            if isinstance(data.get("suggested_fix"), list):
                data["suggested_fix"] = "\n".join(data["suggested_fix"])

            return AnalysisResult(**data)
        except (json.JSONDecodeError, ValueError) as e:
            # Fallback: return the raw response as a summary
            return AnalysisResult(
                failed_stage="Unknown",
                root_cause="Unable to parse structured analysis. See error_summary for raw output.",
                error_summary=raw_response[:500],
                suggested_fix="Review the raw analysis output.",
                related_file="N/A",
                severity="MEDIUM",
                preventive_measure="Ensure logs are complete and well-formatted.",
                failure_type="unknown",
                affected_components=[],
                confidence=0.3,
            )


# Singleton
_log_analyzer = None


def get_log_analyzer() -> LogAnalyzer:
    """Get or create the log analyzer singleton."""
    global _log_analyzer
    if _log_analyzer is None:
        _log_analyzer = LogAnalyzer()
    return _log_analyzer

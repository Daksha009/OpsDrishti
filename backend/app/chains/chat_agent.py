"""
LangChain chat agent for the DevOps assistant.
Uses Google Gemini for conversational AI with DevOps expertise.
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser
from app.prompts.chat import CHAT_PROMPT
from app.config import get_settings
from typing import List, Dict, AsyncIterator


class ChatAgent:
    """Conversational DevOps assistant powered by Gemini."""

    def __init__(self):
        settings = get_settings()
        self.llm = ChatGoogleGenerativeAI(
            model=settings.MODEL_NAME,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.7,
            max_output_tokens=4096,
        )
        self.chain = CHAT_PROMPT | self.llm | StrOutputParser()
        # In-memory conversation history (per session)
        self.sessions: Dict[str, List] = {}

    def _get_history(self, session_id: str) -> List:
        """Get or create conversation history for a session."""
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        return self.sessions[session_id]

    async def chat(self, message: str, session_id: str) -> str:
        """Send a message and get a response."""
        history = self._get_history(session_id)

        response = await self.chain.ainvoke({
            "input": message,
            "chat_history": history,
        })

        # Update history
        history.append(HumanMessage(content=message))
        history.append(AIMessage(content=response))

        # Keep history manageable (last 20 messages)
        if len(history) > 40:
            history[:] = history[-40:]

        return response

    async def chat_stream(self, message: str, session_id: str) -> AsyncIterator[str]:
        """Stream a response token by token."""
        history = self._get_history(session_id)

        full_response = ""
        async for chunk in self.chain.astream({
            "input": message,
            "chat_history": history,
        }):
            full_response += chunk
            yield chunk

        # Update history after streaming completes
        history.append(HumanMessage(content=message))
        history.append(AIMessage(content=full_response))

        if len(history) > 40:
            history[:] = history[-40:]

    def clear_session(self, session_id: str):
        """Clear conversation history for a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]


# Singleton instance
_chat_agent = None


def get_chat_agent() -> ChatAgent:
    """Get or create the chat agent singleton."""
    global _chat_agent
    if _chat_agent is None:
        _chat_agent = ChatAgent()
    return _chat_agent

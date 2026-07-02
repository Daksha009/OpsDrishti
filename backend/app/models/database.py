"""
SQLAlchemy database models and engine setup.
"""

from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, Float,
    create_engine
)
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()


class ChatSession(Base):
    """Stores chat conversation sessions."""
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), unique=True, nullable=False, index=True)
    title = Column(String(256), default="New Chat")
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class ChatMessage(Base):
    """Stores individual chat messages."""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), nullable=False, index=True)
    role = Column(String(16), nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=func.now())


class BuildLog(Base):
    """Stores analyzed build logs."""
    __tablename__ = "build_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_name = Column(String(256), nullable=False)
    build_number = Column(Integer, nullable=True)
    status = Column(String(32), nullable=False)  # SUCCESS, FAILURE, UNSTABLE
    log_text = Column(Text, nullable=True)
    analysis_result = Column(Text, nullable=True)  # JSON string
    severity = Column(String(32), nullable=True)
    root_cause = Column(Text, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    created_at = Column(DateTime, default=func.now())


class GeneratedConfig(Base):
    """Stores generated Jenkinsfiles and Dockerfiles."""
    __tablename__ = "generated_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    config_type = Column(String(32), nullable=False)  # "jenkinsfile" or "dockerfile"
    description = Column(Text, nullable=True)
    generated_content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=func.now())


# Database engine setup
def get_engine(database_url: str):
    """Create database engine."""
    connect_args = {}
    if "sqlite" in database_url:
        connect_args["check_same_thread"] = False
    return create_engine(database_url, connect_args=connect_args, echo=False)


def create_tables(database_url: str):
    """Create all tables in the database."""
    engine = get_engine(database_url)
    Base.metadata.create_all(bind=engine)
    return engine


def get_session_factory(engine):
    """Create a session factory."""
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)

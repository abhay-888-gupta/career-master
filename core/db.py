"""MySQL database: connection, tables (models) and session helper.

Tables (same as the original Prisma schema):
    users, assessments, resumes, cover_letters, industry_insights
"""
import ssl
import uuid
from contextlib import contextmanager
from datetime import datetime

import streamlit as st
from sqlalchemy import (
    JSON,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
    text,
)
from sqlalchemy.engine import URL
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    sessionmaker,
)

from core.config import get_mysql_settings, get_setting


def new_id() -> str:
    return uuid.uuid4().hex[:25]


class Base(DeclarativeBase):
    pass


# --------------------------------------------------------------------------
# Tables
# --------------------------------------------------------------------------
class IndustryInsight(Base):
    __tablename__ = "industry_insights"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    # e.g. "tech-software-development"
    industry: Mapped[str] = mapped_column(String(191), unique=True, index=True)
    # [{role, min, max, median, location}]
    salary_ranges: Mapped[list] = mapped_column(JSON, default=list)
    growth_rate: Mapped[float] = mapped_column(Float, default=0.0)
    demand_level: Mapped[str] = mapped_column(String(20), default="Medium")
    top_skills: Mapped[list] = mapped_column(JSON, default=list)
    market_outlook: Mapped[str] = mapped_column(String(20), default="Neutral")
    key_trends: Mapped[list] = mapped_column(JSON, default=list)
    recommended_skills: Mapped[list] = mapped_column(JSON, default=list)
    last_updated: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    next_update: Mapped[datetime] = mapped_column(DateTime)

    users: Mapped[list["User"]] = relationship(back_populates="industry_insight")


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    email: Mapped[str] = mapped_column(String(191), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(100))
    name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    industry: Mapped[str | None] = mapped_column(
        String(191), ForeignKey("industry_insights.industry"), nullable=True
    )
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    experience: Mapped[int | None] = mapped_column(Integer, nullable=True)
    skills: Mapped[list | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    industry_insight: Mapped[IndustryInsight | None] = relationship(back_populates="users")
    assessments: Mapped[list["Assessment"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    resume: Mapped["Resume | None"] = relationship(
        back_populates="user", cascade="all, delete-orphan", uselist=False
    )
    cover_letters: Mapped[list["CoverLetter"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class Assessment(Base):
    __tablename__ = "assessments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    quiz_score: Mapped[float] = mapped_column(Float)
    # [{question, answer, userAnswer, isCorrect, explanation}]
    questions: Mapped[list] = mapped_column(JSON, default=list)
    category: Mapped[str] = mapped_column(String(50), default="Technical")
    improvement_tip: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user: Mapped[User] = relationship(back_populates="assessments")


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), unique=True)  # one per user
    content: Mapped[str] = mapped_column(Text().with_variant(Text(length=4294967295), "mysql"))
    # Form fields saved too, so the form is refilled next time you open it
    form_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ats_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user: Mapped[User] = relationship(back_populates="resume")


class CoverLetter(Base):
    __tablename__ = "cover_letters"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    content: Mapped[str] = mapped_column(Text)
    job_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    company_name: Mapped[str] = mapped_column(String(200))
    job_title: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(20), default="draft")  # draft / completed
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user: Mapped[User] = relationship(back_populates="cover_letters")


# --------------------------------------------------------------------------
# Connection
# --------------------------------------------------------------------------
def _mysql_url(cfg: dict, with_db: bool = True) -> URL:
    return URL.create(
        "mysql+pymysql",
        username=cfg.get("user", "root"),
        password=cfg.get("password", ""),
        host=cfg.get("host", "localhost"),
        port=int(cfg.get("port", 3306)),
        database=cfg.get("database", "career_coach") if with_db else None,
        query={"charset": "utf8mb4"},
    )


def _connect_args(cfg: dict) -> dict:
    """SSL is needed for most hosted MySQL services (Aiven, TiDB Cloud, etc.)."""
    if cfg.get("ssl_ca"):
        return {"ssl": {"ca": cfg["ssl_ca"]}}
    if str(cfg.get("ssl", "false")).lower() == "true":
        return {"ssl": ssl.create_default_context()}
    return {}


@st.cache_resource(show_spinner=False)
def get_engine():
    # Optional full URL override (used for testing or other providers)
    override = get_setting("DATABASE_URL")
    if override:
        engine = create_engine(override, pool_pre_ping=True)
        Base.metadata.create_all(engine)
        return engine

    cfg = get_mysql_settings()
    if not cfg:
        raise RuntimeError(
            "MySQL settings not found. Add a [mysql] section to .streamlit/secrets.toml "
            "(see README.md)."
        )
    connect_args = _connect_args(cfg)
    db_name = cfg.get("database", "career_coach")

    # Create the database itself if it doesn't exist yet (local MySQL)
    if str(cfg.get("create_database", "true")).lower() == "true":
        server = create_engine(_mysql_url(cfg, with_db=False), connect_args=connect_args)
        with server.connect() as conn:
            conn.execute(
                text(
                    f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            )
        server.dispose()

    engine = create_engine(
        _mysql_url(cfg),
        connect_args=connect_args,
        pool_pre_ping=True,
        pool_recycle=280,
    )
    Base.metadata.create_all(engine)  # creates the 5 tables if missing
    return engine


@st.cache_resource(show_spinner=False)
def _session_factory():
    return sessionmaker(bind=get_engine(), expire_on_commit=False)


@contextmanager
def get_session():
    """with get_session() as s: ...  -> commits on success, rolls back on error."""
    session = _session_factory()()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

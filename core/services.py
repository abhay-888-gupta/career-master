"""App logic (same job as the original `actions/` folder)."""
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from core import ai
from core.db import (
    Assessment,
    CoverLetter,
    IndustryInsight,
    Resume,
    User,
    get_session,
)

REFRESH_DAYS = 7


# --------------------------------------------------------------------------
# Profile / onboarding
# --------------------------------------------------------------------------
def _create_or_refresh_insight(s, industry: str, existing: IndustryInsight | None = None):
    data = ai.generate_industry_insights(industry)  # slow call (can take ~30 s)
    now = datetime.utcnow()

    def _fill(row: IndustryInsight) -> IndustryInsight:
        for key, value in data.items():
            setattr(row, key, value)
        row.last_updated = now
        row.next_update = now + timedelta(days=REFRESH_DAYS)
        return row

    if existing is None:
        # Another run (double click / page rerun) may have saved this industry
        # while Gemini was answering, so look again before inserting.
        existing = s.scalar(select(IndustryInsight).where(IndustryInsight.industry == industry))

    if existing is not None:
        _fill(existing)
        s.flush()
        return existing

    row = _fill(IndustryInsight(industry=industry))
    try:
        with s.begin_nested():  # savepoint: a duplicate only undoes this insert
            s.add(row)
            s.flush()
        return row
    except IntegrityError:
        existing = s.scalar(select(IndustryInsight).where(IndustryInsight.industry == industry))
        _fill(existing)
        s.flush()
        return existing


def update_profile(user_id: str, industry: str, experience: int, bio: str, skills: list[str]):
    """Saves onboarding/profile details. Generates industry insights if new."""
    with get_session() as s:
        insight = s.scalar(select(IndustryInsight).where(IndustryInsight.industry == industry))
        if insight is None:
            _create_or_refresh_insight(s, industry)
        user = s.get(User, user_id)
        user.industry = industry
        user.experience = experience
        user.bio = bio or None
        user.skills = skills or []
        return user


# --------------------------------------------------------------------------
# Dashboard insights (replaces the weekly Inngest cron job)
# --------------------------------------------------------------------------
def get_industry_insights(user: User) -> tuple[IndustryInsight, str | None]:
    """Returns (insight, warning). Refreshes automatically once a week."""
    warning = None
    with get_session() as s:
        insight = s.scalar(
            select(IndustryInsight).where(IndustryInsight.industry == user.industry)
        )
        if insight is None:
            insight = _create_or_refresh_insight(s, user.industry)
        elif insight.next_update and insight.next_update <= datetime.utcnow():
            try:
                insight = _create_or_refresh_insight(s, user.industry, insight)
            except ai.AIError as exc:
                warning = f"Couldn't refresh insights, showing the last saved data. ({exc})"
        return insight, warning


def force_refresh_insights(user: User) -> IndustryInsight:
    with get_session() as s:
        insight = s.scalar(
            select(IndustryInsight).where(IndustryInsight.industry == user.industry)
        )
        return _create_or_refresh_insight(s, user.industry, insight)


# --------------------------------------------------------------------------
# Resume
# --------------------------------------------------------------------------
def get_resume(user_id: str) -> Resume | None:
    with get_session() as s:
        return s.scalar(select(Resume).where(Resume.user_id == user_id))


def save_resume(user_id: str, content: str, form_data: dict | None) -> Resume:
    with get_session() as s:
        resume = s.scalar(select(Resume).where(Resume.user_id == user_id))
        if resume is None:
            resume = Resume(user_id=user_id, content=content, form_data=form_data)
            s.add(resume)
        else:
            resume.content = content
            resume.form_data = form_data
        s.flush()
        return resume


# --------------------------------------------------------------------------
# Cover letters
# --------------------------------------------------------------------------
def create_cover_letter(user: User, company_name: str, job_title: str, job_description: str):
    content = ai.generate_cover_letter(user, job_title, company_name, job_description)
    with get_session() as s:
        letter = CoverLetter(
            user_id=user.id,
            content=content,
            job_description=job_description,
            company_name=company_name,
            job_title=job_title,
            status="completed",
        )
        s.add(letter)
        s.flush()
        return letter


def get_cover_letters(user_id: str) -> list[CoverLetter]:
    with get_session() as s:
        return list(
            s.scalars(
                select(CoverLetter)
                .where(CoverLetter.user_id == user_id)
                .order_by(CoverLetter.created_at.desc())
            )
        )


def update_cover_letter(user_id: str, letter_id: str, content: str):
    with get_session() as s:
        letter = s.scalar(
            select(CoverLetter).where(CoverLetter.id == letter_id, CoverLetter.user_id == user_id)
        )
        if letter:
            letter.content = content


def delete_cover_letter(user_id: str, letter_id: str):
    with get_session() as s:
        letter = s.scalar(
            select(CoverLetter).where(CoverLetter.id == letter_id, CoverLetter.user_id == user_id)
        )
        if letter:
            s.delete(letter)


# --------------------------------------------------------------------------
# Interview assessments
# --------------------------------------------------------------------------
def save_quiz_result(user: User, questions: list[dict], answers: list, score: float):
    results = [
        {
            "question": q["question"],
            "answer": q["correctAnswer"],
            "userAnswer": answers[i],
            "isCorrect": q["correctAnswer"] == answers[i],
            "explanation": q.get("explanation", ""),
        }
        for i, q in enumerate(questions)
    ]
    wrong = [r for r in results if not r["isCorrect"]]

    tip = None
    if wrong:
        try:
            tip = ai.generate_improvement_tip(user.industry, wrong)
        except ai.AIError:
            tip = None  # continue without a tip, like the original

    with get_session() as s:
        assessment = Assessment(
            user_id=user.id,
            quiz_score=score,
            questions=results,
            category="Technical",
            improvement_tip=tip,
        )
        s.add(assessment)
        s.flush()
        return assessment


def get_assessments(user_id: str) -> list[Assessment]:
    """Oldest first (used for the chart)."""
    with get_session() as s:
        return list(
            s.scalars(
                select(Assessment)
                .where(Assessment.user_id == user_id)
                .order_by(Assessment.created_at.asc())
            )
        )

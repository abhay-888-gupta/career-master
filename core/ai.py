"""All Google Gemini calls. Prompts are the same ones the original app used."""
import json
import random
import re
import time

import streamlit as st

from core.config import get_setting

DEFAULT_MODEL = "gemini-3.5-flash"


class AIError(Exception):
    """Raised with a friendly message when Gemini fails."""


@st.cache_resource(show_spinner=False)
def _client():
    from google import genai

    api_key = get_setting("GEMINI_API_KEY")
    if not api_key:
        raise AIError("GEMINI_API_KEY is missing. Add it to .streamlit/secrets.toml.")
    return genai.Client(api_key=api_key)


def _model() -> str:
    return get_setting("GEMINI_MODEL", DEFAULT_MODEL)


# Backup models, tried in order when the main model is busy (503 / overloaded).
# Can be changed in secrets.toml:  GEMINI_FALLBACK_MODELS = "model-a, model-b"
DEFAULT_FALLBACK_MODELS = "gemini-3.5-flash-lite, gemini-3.1-flash-lite"
RETRIES_PER_MODEL = 3

# Error codes that are temporary on Google's side, so trying again can help
_RETRYABLE_CODES = {429, 500, 502, 503, 504}


def _models_to_try() -> list[str]:
    fallbacks = get_setting("GEMINI_FALLBACK_MODELS", DEFAULT_FALLBACK_MODELS) or ""
    models = [_model()] + [m.strip() for m in str(fallbacks).split(",") if m.strip()]
    return list(dict.fromkeys(models))  # remove duplicates, keep order


def _friendly_message(exc: Exception) -> str:
    code = getattr(exc, "code", None)
    if code == 503:
        return "The AI service is very busy right now. Please try again in a few minutes."
    if code == 429:
        return "Too many AI requests in a short time. Please wait a minute and try again."
    if code in (500, 502, 504):
        return "The AI service had a temporary problem. Please try again shortly."
    return f"Gemini request failed: {exc}"


def _call_with_retries(call):
    """Runs call(model) with retries, then backup models, on busy/overload errors."""
    from google.genai import errors

    last_exc = None
    for model in _models_to_try():
        for attempt in range(RETRIES_PER_MODEL):
            try:
                return call(model)
            except AIError:
                raise
            except errors.APIError as exc:
                if getattr(exc, "code", None) not in _RETRYABLE_CODES:
                    # Wrong key, wrong model name, bad request: retrying won't help
                    raise AIError(f"Gemini request failed: {exc}") from exc
                last_exc = exc
                if attempt < RETRIES_PER_MODEL - 1:
                    time.sleep(2 ** attempt + random.random())  # ~1s, then ~2s
            except Exception as exc:  # network problem, etc.
                raise AIError(f"Gemini request failed: {exc}") from exc
    raise AIError(_friendly_message(last_exc)) from last_exc


def _generate(prompt: str, as_json: bool = False) -> str:
    from google.genai import types

    config = types.GenerateContentConfig(
        response_mime_type="application/json" if as_json else "text/plain"
    )
    response = _call_with_retries(
        lambda model: _client().models.generate_content(
            model=model, contents=prompt, config=config
        )
    )
    text = (response.text or "").strip()
    if not text:
        raise AIError("Gemini returned an empty response. Please try again.")
    return text


def _parse_json(text: str):
    cleaned = re.sub(r"```(?:json)?\n?", "", text).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise AIError("Gemini returned invalid JSON. Please try again.") from exc


def _as_list(value) -> list:
    if isinstance(value, list):
        return [str(v) for v in value]
    if isinstance(value, str) and value:
        return [v.strip() for v in value.split(",") if v.strip()]
    return []


def _as_float(value, default=0.0) -> float:
    try:
        return float(str(value).replace("%", "").replace(",", ""))
    except (TypeError, ValueError):
        return default


# --------------------------------------------------------------------------
# Industry insights (dashboard)
# --------------------------------------------------------------------------
def generate_industry_insights(industry: str) -> dict:
    prompt = f"""
          Analyze the current state of the {industry} industry and provide insights in ONLY the following JSON format without any additional notes or explanations:
          {{
            "salaryRanges": [
              {{ "role": "string", "min": number, "max": number, "median": number, "location": "string" }}
            ],
            "growthRate": number,
            "demandLevel": "High" | "Medium" | "Low",
            "topSkills": ["skill1", "skill2"],
            "marketOutlook": "Positive" | "Neutral" | "Negative",
            "keyTrends": ["trend1", "trend2"],
            "recommendedSkills": ["skill1", "skill2"]
          }}

          IMPORTANT: Return ONLY the JSON. No additional text, notes, or markdown formatting.
          Include at least 5 common roles for salary ranges.
          Growth rate should be a percentage.
          Include at least 5 skills and trends.
        """
    data = _parse_json(_generate(prompt, as_json=True))

    salary_ranges = []
    for r in data.get("salaryRanges", []) or []:
        if not isinstance(r, dict):
            continue
        salary_ranges.append(
            {
                "role": str(r.get("role", "Role")),
                "min": _as_float(r.get("min")),
                "max": _as_float(r.get("max")),
                "median": _as_float(r.get("median")),
                "location": str(r.get("location", "")),
            }
        )

    # Column names used in the database
    return {
        "salary_ranges": salary_ranges,
        "growth_rate": _as_float(data.get("growthRate")),
        "demand_level": str(data.get("demandLevel", "Medium")),
        "top_skills": _as_list(data.get("topSkills")),
        "market_outlook": str(data.get("marketOutlook", "Neutral")),
        "key_trends": _as_list(data.get("keyTrends")),
        "recommended_skills": _as_list(data.get("recommendedSkills")),
    }


# --------------------------------------------------------------------------
# Interview quiz
# --------------------------------------------------------------------------
def generate_quiz(industry: str, skills: list | None) -> list[dict]:
    skills_text = f" with expertise in {', '.join(skills)}" if skills else ""
    prompt = f"""
    Generate 10 technical interview questions for a {industry} professional{skills_text}.

    Each question should be multiple choice with 4 options.

    Return the response in this JSON format only, no additional text:
    {{
      "questions": [
        {{
          "question": "string",
          "options": ["string", "string", "string", "string"],
          "correctAnswer": "string",
          "explanation": "string"
        }}
      ]
    }}
  """
    data = _parse_json(_generate(prompt, as_json=True))
    questions = []
    for q in data.get("questions", []) or []:
        options = [str(o) for o in (q.get("options") or [])]
        correct = str(q.get("correctAnswer", ""))
        if not q.get("question") or len(options) < 2:
            continue
        if correct not in options:  # keep quiz consistent
            options[-1] = correct
        questions.append(
            {
                "question": str(q["question"]),
                "options": options,
                "correctAnswer": correct,
                "explanation": str(q.get("explanation", "")),
            }
        )
    if not questions:
        raise AIError("Could not generate quiz questions. Please try again.")
    return questions


def generate_improvement_tip(industry: str, wrong_answers: list[dict]) -> str:
    wrong_text = "\n\n".join(
        f'Question: "{q["question"]}"\nCorrect Answer: "{q["answer"]}"\nUser Answer: "{q["userAnswer"]}"'
        for q in wrong_answers
    )
    prompt = f"""
      The user got the following {industry} technical interview questions wrong:

      {wrong_text}

      Based on these mistakes, provide a concise, specific improvement tip.
      Focus on the knowledge gaps revealed by these wrong answers.
      Keep the response under 2 sentences and make it encouraging.
      Don't explicitly mention the mistakes, instead focus on what to learn/practice.
    """
    return _generate(prompt)


# --------------------------------------------------------------------------
# Resume
# --------------------------------------------------------------------------
def improve_resume_text(current: str, entry_type: str, industry: str) -> str:
    prompt = f"""
    As an expert resume writer, improve the following {entry_type} description for a {industry} professional.
    Make it more impactful, quantifiable, and aligned with industry standards.
    Current content: "{current}"

    Requirements:
    1. Use action verbs
    2. Include metrics and results where possible
    3. Highlight relevant technical skills
    4. Keep it concise but detailed
    5. Focus on achievements over responsibilities
    6. Use industry-specific keywords

    Format the response as a single paragraph without any additional text or explanations.
  """
    return _generate(prompt)


# --------------------------------------------------------------------------
# Cover letter
# --------------------------------------------------------------------------
def generate_cover_letter(user, job_title: str, company_name: str, job_description: str) -> str:
    prompt = f"""
    Write a professional cover letter for a {job_title} position at {company_name}.

    About the candidate:
    - Name: {user.name}
    - Industry: {user.industry}
    - Years of Experience: {user.experience}
    - Skills: {", ".join(user.skills or [])}
    - Professional Background: {user.bio}

    Job Description:
    {job_description}

    Requirements:
    1. Use a professional, enthusiastic tone
    2. Highlight relevant skills and experience
    3. Show understanding of the company's needs
    4. Keep it concise (max 400 words)
    5. Use proper business letter formatting in markdown
    6. Include specific examples of achievements
    7. Relate candidate's background to job requirements

    Format the letter in markdown.
  """
    return _generate(prompt)


# --------------------------------------------------------------------------
# Career chatbot
# --------------------------------------------------------------------------
CHAT_HISTORY_LIMIT = 20  # last N messages sent to Gemini (keeps requests small)


def _career_system_prompt(user) -> str:
    industry = (user.industry or "not set").replace("-", " ")
    skills = ", ".join(user.skills or []) or "not listed"
    return f"""
You are Career Master, a friendly and practical AI career coach.

The person you are talking to:
- Industry: {industry}
- Years of experience: {user.experience if user.experience is not None else "not given"}
- Skills: {skills}
- Bio: {user.bio or "not given"}

Rules:
- Only help with career topics: job search, resumes, cover letters, interviews,
  skills to learn, career switches, salaries and negotiation, internships,
  higher studies, workplace situations and professional growth.
- If the question is not about careers, say politely that you can only help with
  career questions, and suggest a career question they could ask instead.
- Use their profile above to make advice specific, but don't repeat it back.
- Be concise: short paragraphs or bullet points, with concrete next steps.
- If you are unsure about a fact (salaries, company policies, dates), say so.
"""


def career_chat_stream(user, messages: list[dict]):
    """Streams Gemini's reply. messages = [{"role": "user"|"assistant", "content": str}]."""
    from google.genai import types

    contents = [
        types.Content(
            role="model" if m["role"] == "assistant" else "user",
            parts=[types.Part(text=m["content"])],
        )
        for m in messages[-CHAT_HISTORY_LIMIT:]
    ]
    config = types.GenerateContentConfig(system_instruction=_career_system_prompt(user))

    def _start(model):
        # Busy errors show up when the stream starts, so retry until the
        # first chunk arrives. After that we can't retry without repeating text.
        stream = iter(
            _client().models.generate_content_stream(
                model=model, contents=contents, config=config
            )
        )
        first = next(stream, None)
        return first, stream

    first, stream = _call_with_retries(_start)
    try:
        if first is not None and first.text:
            yield first.text
        for chunk in stream:
            if chunk.text:
                yield chunk.text
    except Exception as exc:
        raise AIError(_friendly_message(exc)) from exc

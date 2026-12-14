"""Interview Preparation: stats, performance chart, past quizzes, mock quiz."""
import plotly.graph_objects as go
import streamlit as st

from core import ai, services
from core.auth import require_user
from core.ui import fmt_date, page_title

user = require_user()
ss = st.session_state
ss.setdefault("iv_mode", "overview")  # overview | quiz


def reset_quiz():
    for k in ("iv_questions", "iv_answers", "iv_idx", "iv_show_exp", "iv_result"):
        ss.pop(k, None)


def open_quiz():
    reset_quiz()
    ss.iv_mode = "quiz"


def back_to_overview():
    reset_quiz()
    ss.iv_mode = "overview"


def render_result(result: dict):
    st.markdown("### 🏆 Quiz Results")
    st.markdown(f"<h2 style='text-align:center'>{result['score']:.1f}%</h2>", unsafe_allow_html=True)
    st.progress(min(max(result["score"], 0), 100) / 100)

    if result.get("tip"):
        with st.container(border=True):
            st.markdown("**Improvement Tip:**")
            st.write(result["tip"])

    st.markdown("#### Question Review")
    for q in result["questions"]:
        with st.container(border=True):
            mark = "✅" if q["isCorrect"] else "❌"
            st.markdown(f"**{q['question']}** {mark}")
            st.caption(f"Your answer: {q['userAnswer']}")
            if not q["isCorrect"]:
                st.caption(f"Correct answer: {q['answer']}")
            st.info(f"**Explanation:** {q.get('explanation', '')}")


def as_result(a) -> dict:
    return {"score": a.quiz_score, "tip": a.improvement_tip, "questions": a.questions or []}


@st.dialog("Quiz Results", width="large")
def show_past_result(result: dict):
    render_result(result)


# ======================================================== mock quiz
if ss.iv_mode == "quiz":
    st.button("Back to Interview Preparation", icon=":material/arrow_back:", type="tertiary",
              on_click=back_to_overview)
    page_title("Mock Interview", "Test your knowledge with industry-specific questions")

    # ---- finished: show results
    if ss.get("iv_result"):
        render_result(ss.iv_result)
        c1, c2 = st.columns(2)
        c1.button("Start New Quiz", type="primary", width="stretch", on_click=open_quiz)
        c2.button("Back to overview", width="stretch", on_click=back_to_overview)
        st.stop()

    # ---- not started yet
    if not ss.get("iv_questions"):
        with st.container(border=True):
            st.markdown("#### Ready to test your knowledge?")
            st.caption(
                "This quiz contains 10 questions specific to your industry and skills. "
                "Take your time and choose the best answer for each question."
            )
            if st.button("Start Quiz", type="primary", width="stretch"):
                try:
                    with st.spinner("Generating questions for you..."):
                        questions = ai.generate_quiz(user.industry, user.skills)
                    ss.iv_questions = questions
                    ss.iv_answers = [None] * len(questions)
                    ss.iv_idx = 0
                    ss.iv_show_exp = False
                    st.rerun()
                except ai.AIError as exc:
                    st.error(f"Failed to generate quiz questions: {exc}")
        st.stop()

    # ---- in progress
    questions, idx = ss.iv_questions, ss.iv_idx
    q = questions[idx]
    with st.container(border=True):
        st.progress((idx + 1) / len(questions), text=f"Question {idx + 1} of {len(questions)}")
        st.markdown(f"#### {q['question']}")
        prev = ss.iv_answers[idx]
        choice = st.radio(
            "Choose your answer",
            q["options"],
            index=q["options"].index(prev) if prev in q["options"] else None,
            key=f"iv_choice_{idx}",
            label_visibility="collapsed",
        )
        ss.iv_answers[idx] = choice

        if ss.iv_show_exp:
            st.info(f"**Explanation:** {q['explanation']}")

        c1, _, c2 = st.columns([1, 2, 1])
        if not ss.iv_show_exp and c1.button(
            "Show Explanation", disabled=choice is None, width="stretch"
        ):
            ss.iv_show_exp = True
            st.rerun()

        last = idx == len(questions) - 1
        if c2.button(
            "Finish Quiz" if last else "Next Question",
            type="primary",
            disabled=choice is None,
            width="stretch",
        ):
            if not last:
                ss.iv_idx += 1
                ss.iv_show_exp = False
                st.rerun()
            correct = sum(a == qq["correctAnswer"] for a, qq in zip(ss.iv_answers, questions))
            score = correct / len(questions) * 100
            try:
                with st.spinner("Saving your results..."):
                    assessment = services.save_quiz_result(user, questions, ss.iv_answers, score)
                ss.iv_result = as_result(assessment)
                ss["flash"] = "Quiz completed!"
                st.rerun()
            except Exception as exc:
                st.error(f"Failed to save quiz results: {exc}")

# ======================================================== overview
else:
    page_title("Interview Preparation")
    assessments = services.get_assessments(user.id)  # oldest first

    avg = sum(a.quiz_score for a in assessments) / len(assessments) if assessments else 0
    total_q = sum(len(a.questions or []) for a in assessments)
    latest = assessments[-1].quiz_score if assessments else 0

    c1, c2, c3 = st.columns(3)
    with c1.container(border=True):
        st.metric("🏆 Average Score", f"{avg:.1f}%")
        st.caption("Across all assessments")
    with c2.container(border=True):
        st.metric("🧠 Questions Practiced", total_q)
        st.caption("Total questions")
    with c3.container(border=True):
        st.metric("🎯 Latest Score", f"{latest:.1f}%")
        st.caption("Most recent quiz")

    with st.container(border=True):
        st.markdown("#### Performance Trend")
        st.caption("Your quiz scores over time")
        if assessments:
            fig = go.Figure(
                go.Scatter(
                    x=[fmt_date(a.created_at, "%b %d, %H:%M") for a in assessments],
                    y=[round(a.quiz_score, 1) for a in assessments],
                    mode="lines+markers",
                    line=dict(color="#2dd4bf", width=3),
                    hovertemplate="Score: %{y}%<br>%{x}<extra></extra>",
                )
            )
            fig.update_layout(
                height=320,
                margin=dict(l=10, r=10, t=10, b=10),
                yaxis=dict(range=[0, 100], title="Score (%)"),
                xaxis=dict(type="category"),
            )
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        else:
            st.info("Take your first quiz to see your progress here.")

    with st.container(border=True):
        h, b = st.columns([4, 1], vertical_alignment="center")
        h.markdown("#### Recent Quizzes")
        h.caption("Review your past quiz performance")
        b.button("Start New Quiz", type="primary", width="stretch", on_click=open_quiz)

        for i, a in enumerate(assessments, start=1):
            with st.container(border=True):
                c1, c2, c3 = st.columns([2, 3, 1], vertical_alignment="center")
                c1.markdown(f"**Quiz {i}** · Score: {a.quiz_score:.1f}%")
                c2.caption(fmt_date(a.created_at, "%B %d, %Y %H:%M"))
                if c3.button("View", key=f"quiz_{a.id}", width="stretch"):
                    show_past_result(as_result(a))
                if a.improvement_tip:
                    st.caption(a.improvement_tip)

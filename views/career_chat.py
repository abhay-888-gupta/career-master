"""Career Chat: ask the AI coach any career question."""
import streamlit as st

from core import ai
from core.auth import require_user
from core.ui import page_title

user = require_user()
ss = st.session_state
ss.setdefault("chat_messages", [])

STARTERS = [
    "How do I get my first job in my field?",
    "Which skills should I learn next?",
    "How can I make my resume stand out?",
    "How do I answer 'Tell me about yourself'?",
]

col_title, col_btn = st.columns([4, 1], vertical_alignment="bottom")
with col_title:
    page_title("Career Chat", "Ask anything about jobs, skills, interviews or your career path")
with col_btn:
    if ss.chat_messages and st.button("New chat", icon=":material/refresh:", width="stretch"):
        ss.chat_messages = []
        st.rerun()

# ---------------------------------------------------------------- history
for msg in ss.chat_messages:
    with st.chat_message(msg["role"], avatar=":material/person:" if msg["role"] == "user"
                         else ":material/smart_toy:"):
        st.markdown(msg["content"])

# ---------------------------------------------------------------- input
question = st.chat_input("Ask a career question...")

if not ss.chat_messages and not question:
    st.caption("Try one of these:")
    cols = st.columns(2)
    for i, starter in enumerate(STARTERS):
        if cols[i % 2].button(starter, key=f"starter_{i}", width="stretch"):
            question = starter

if question:
    ss.chat_messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(question)

    with st.chat_message("assistant", avatar=":material/smart_toy:"):
        try:
            answer = st.write_stream(ai.career_chat_stream(user, ss.chat_messages))
        except ai.AIError as exc:
            st.error(str(exc))
            ss.chat_messages.pop()  # drop the unanswered question so they can retry
            st.stop()

    ss.chat_messages.append({"role": "assistant", "content": answer or ""})
    st.rerun()  # redraw so the starter buttons disappear

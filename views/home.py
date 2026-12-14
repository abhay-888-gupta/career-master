"""Landing page (simple, no animations)."""
import streamlit as st

from core.config import LOGO

from core.auth import get_current_user, is_onboarded
from core.data import FAQS, FEATURES, HOW_IT_WORKS, STATS, TESTIMONIALS
from core.ui import footer, page_title


def get_started():
    user = get_current_user()
    if user is None:
        st.switch_page("views/login.py")
    elif not is_onboarded(user):
        st.switch_page("views/onboarding.py")
    else:
        st.switch_page("views/dashboard.py")


# ---------------- Hero ----------------
st.write("")
_, mid, _ = st.columns([1, 3, 1])
with mid:
    st.image(LOGO, width=320)
    page_title("Your AI Career Coach for Professional Success", center=True)
    st.markdown(
        '<p class="cm-sub cm-center" style="font-size:1.15rem">Advance your career with '
        "personalized guidance, interview prep, and AI-powered tools for job success.</p>",
        unsafe_allow_html=True,
    )
    _, b, _ = st.columns([1, 1, 1])
    if b.button("Get Started", type="primary", width="stretch"):
        get_started()

st.divider()

# ---------------- Features ----------------
st.subheader("Powerful Features for Your Career Growth")
cols = st.columns(4)
for col, f in zip(cols, FEATURES):
    with col.container(border=True, height="stretch"):
        st.markdown(f"### {f['icon']}")
        st.markdown(f"**{f['title']}**")
        st.caption(f["description"])

st.write("")

# ---------------- Stats ----------------
cols = st.columns(4)
for col, (value, label) in zip(cols, STATS):
    col.metric(label, value)

st.divider()

# ---------------- How it works ----------------
st.subheader("How It Works")
st.caption("Four simple steps to accelerate your career growth")
cols = st.columns(4)
for i, (col, step) in enumerate(zip(cols, HOW_IT_WORKS), start=1):
    with col.container(border=True, height="stretch"):
        st.markdown(f"### {step['icon']}")
        st.markdown(f"**{i}. {step['title']}**")
        st.caption(step["description"])

st.divider()

# ---------------- Testimonials ----------------
st.subheader("What Our Users Say")
cols = st.columns(3)
for col, t in zip(cols, TESTIMONIALS):
    with col.container(border=True, height="stretch"):
        st.markdown(f"*“{t['quote']}”*")
        st.markdown(f"**{t['author']}**  \n{t['role']} · {t['company']}")

st.divider()

# ---------------- FAQ ----------------
st.subheader("Frequently Asked Questions")
st.caption("Find answers to common questions about our platform")
for faq in FAQS:
    with st.expander(faq["question"]):
        st.write(faq["answer"])

st.divider()

# ---------------- Call to action ----------------
with st.container(border=True):
    st.markdown(
        '<h2 class="cm-center">Ready to Accelerate Your Career?</h2>'
        '<p class="cm-sub cm-center">Join thousands of professionals who are advancing '
        "their careers with AI-powered guidance.</p>",
        unsafe_allow_html=True,
    )
    _, b, _ = st.columns([2, 1, 2])
    if b.button("Start Your Journey Today →", key="cta", width="stretch"):
        get_started()

footer()

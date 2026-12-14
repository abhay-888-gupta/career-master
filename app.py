"""Career Master - AI Career Coach (Python + Streamlit + MySQL)

Run with:   streamlit run app.py
"""
import streamlit as st

from core.config import ICON, LOGO

st.set_page_config(
    page_title="Career Master - AI Career Coach",
    page_icon=ICON,
    layout="wide",
)

from core.auth import get_current_user, is_onboarded, log_out  # noqa: E402
from core.db import get_engine  # noqa: E402
from core.ui import load_css  # noqa: E402

load_css()
st.logo(LOGO, icon_image=ICON, size="large")

# ---------------------------------------------------------------- database
try:
    get_engine()
except Exception as exc:
    st.error("Could not connect to the MySQL database.")
    st.code(str(exc))
    st.info(
        "Check that MySQL is running and that the [mysql] details in "
        "`.streamlit/secrets.toml` (host, user, password, database) are correct. "
        "See README.md → Troubleshooting."
    )
    get_engine.clear()  # try again on the next refresh
    st.stop()

user = get_current_user()
onboarded = is_onboarded(user)

# ---------------------------------------------------------------- pages
home = st.Page("views/home.py", title="Home", icon=":material/home:", default=user is None)
login = st.Page("views/login.py", title="Log in / Sign up", icon=":material/login:")
onboarding = st.Page(
    "views/onboarding.py",
    title="My Profile" if onboarded else "Complete Profile",
    icon=":material/person:",
    default=user is not None and not onboarded,
)
dashboard = st.Page(
    "views/dashboard.py",
    title="Industry Insights",
    icon=":material/insights:",
    default=onboarded,
)
resume = st.Page("views/resume.py", title="Resume Builder", icon=":material/description:")
cover = st.Page("views/cover_letters.py", title="Cover Letters", icon=":material/edit_note:")
interview = st.Page("views/interview.py", title="Interview Prep", icon=":material/school:")
chat = st.Page("views/career_chat.py", title="Career Chat", icon=":material/forum:")

if user is None:
    pages = [home, login]
elif not onboarded:
    pages = {"": [home], "Get started": [onboarding]}
else:
    pages = {
        "": [home],
        "Growth Tools": [dashboard, chat, resume, cover, interview],
        "Account": [onboarding],
    }

nav = st.navigation(pages)

# Redirect requested by a page (e.g. after login / onboarding)
target = st.session_state.pop("goto", None)
if target:
    st.switch_page(target)

flash = st.session_state.pop("flash", None)
if flash:
    st.toast(flash, icon="✅")

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    if user:
        st.markdown(f"**{user.name or 'User'}**  \n{user.email}")
        if st.button("Log out", icon=":material/logout:", width="stretch"):
            log_out()
            st.rerun()

nav.run()

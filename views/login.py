"""Log in / Sign up (replaces Clerk)."""
import streamlit as st

from core.config import LOGO

from core.auth import log_in, sign_up
from core.ui import page_title

_, mid, _ = st.columns([1, 1.4, 1])
with mid:
    st.image(LOGO, width=260)
    page_title("Welcome", "Log in or create a free account to get started.")

    tab_login, tab_signup = st.tabs(["Log in", "Sign up"])

    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="you@example.com")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary", width="stretch")
        if submitted:
            ok, msg = log_in(email, password)
            if ok:
                st.rerun()  # navigation sends you to onboarding / dashboard
            else:
                st.error(msg)

    with tab_signup:
        with st.form("signup_form"):
            name = st.text_input("Full name", placeholder="Your name")
            email = st.text_input("Email", placeholder="you@example.com", key="su_email")
            password = st.text_input("Password", type="password", help="At least 6 characters")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account", type="primary", width="stretch")
        if submitted:
            ok, msg = sign_up(name, email, password, confirm)
            if ok:
                st.rerun()
            else:
                st.error(msg)

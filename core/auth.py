"""Login / signup stored in MySQL (replaces Clerk). Passwords are bcrypt-hashed."""
import re

import bcrypt
import streamlit as st
from sqlalchemy import select

from core.db import User, get_session

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:
        return False


def sign_up(name: str, email: str, password: str, confirm: str) -> tuple[bool, str]:
    name, email = name.strip(), email.strip().lower()
    if not name:
        return False, "Please enter your name."
    if not EMAIL_RE.match(email):
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if len(password.encode()) > 72:
        return False, "Password is too long (max 72 characters)."
    if password != confirm:
        return False, "Passwords do not match."

    with get_session() as s:
        if s.scalar(select(User).where(User.email == email)):
            return False, "An account with this email already exists. Please log in."
        user = User(name=name, email=email, password_hash=hash_password(password))
        s.add(user)
        s.flush()
        st.session_state["user_id"] = user.id
    return True, "Account created!"


def log_in(email: str, password: str) -> tuple[bool, str]:
    email = email.strip().lower()
    with get_session() as s:
        user = s.scalar(select(User).where(User.email == email))
        if not user or not verify_password(password, user.password_hash):
            return False, "Invalid email or password."
        st.session_state["user_id"] = user.id
    return True, "Logged in!"


def log_out():
    for key in list(st.session_state.keys()):
        del st.session_state[key]


def get_current_user() -> User | None:
    """Fresh copy of the logged-in user from the database (or None)."""
    user_id = st.session_state.get("user_id")
    if not user_id:
        return None
    with get_session() as s:
        user = s.get(User, user_id)
    if user is None:  # account deleted / DB reset
        st.session_state.pop("user_id", None)
    return user


def require_user() -> User:
    """Use at the top of protected pages."""
    user = get_current_user()
    if user is None:
        st.warning("Please log in to continue.")
        st.stop()
    return user


def is_onboarded(user: User | None) -> bool:
    return bool(user and user.industry)

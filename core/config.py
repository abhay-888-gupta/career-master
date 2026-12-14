"""Reads settings from .streamlit/secrets.toml (or environment variables)."""
import os
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
LOGO = str(ROOT / "assets" / "logo.png")
ICON = str(ROOT / "assets" / "icon.png")


def get_setting(key: str, default=None):
    """Environment variable first, then st.secrets, then the default."""
    if os.environ.get(key):
        return os.environ[key]
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:  # no secrets.toml file yet
        pass
    return default


def get_mysql_settings() -> dict:
    """Returns the [mysql] block from secrets.toml as a plain dict."""
    try:
        if "mysql" in st.secrets:
            return dict(st.secrets["mysql"])
    except Exception:
        pass
    return {}

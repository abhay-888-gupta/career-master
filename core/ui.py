"""Small shared UI helpers (no animations)."""
import html
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import streamlit as st

from core.config import get_setting

CSS = """
<style>
.cm-title {
    font-weight: 800;
    font-size: 2.6rem;
    line-height: 1.15;
    margin: 0 0 .25rem 0;
    background: linear-gradient(90deg, #a5b4fc, #2dd4bf);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}
.cm-sub { color: #9ca3af; margin-bottom: 1rem; }
.cm-badge {
    display: inline-block;
    padding: 2px 10px;
    margin: 2px 4px 2px 0;
    border-radius: 999px;
    font-size: .8rem;
    border: 1px solid #374151;
    background: #1f2937;
    color: #e5e7eb;
}
.cm-badge.outline { background: transparent; }
.cm-bar { height: 8px; border-radius: 999px; margin-top: .5rem; }
.cm-muted { color: #9ca3af; font-size: .85rem; }
.cm-center { text-align: center; }
.cm-footer { text-align: center; color: #9ca3af; padding: 2rem 0 1rem 0; font-size: .9rem; }
</style>
"""


def load_css():
    st.markdown(CSS, unsafe_allow_html=True)


def page_title(title: str, subtitle: str | None = None, center: bool = False):
    cls = " cm-center" if center else ""
    st.markdown(f'<div class="cm-title{cls}">{html.escape(title)}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="cm-sub{cls}">{html.escape(subtitle)}</div>', unsafe_allow_html=True)


def badges(items, outline: bool = False) -> str:
    cls = "cm-badge outline" if outline else "cm-badge"
    return "".join(f'<span class="{cls}">{html.escape(str(i))}</span>' for i in items or [])


def footer():
    st.markdown('<div class="cm-footer">© Career Master · AI Career Coach</div>', unsafe_allow_html=True)


# ---------------- dates (stored in UTC, shown in local time) ----------------
def _tz():
    try:
        return ZoneInfo(get_setting("TIMEZONE", "Asia/Kolkata"))
    except Exception:
        return timezone.utc


def to_local(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(_tz())


def fmt_date(dt, pattern="%d/%m/%Y") -> str:
    local = to_local(dt)
    return local.strftime(pattern) if local else "-"


def humanize_until(dt: datetime | None) -> str:
    """'in 6 days' / '3 hours ago'."""
    if dt is None:
        return "-"
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    seconds = (dt - datetime.now(timezone.utc)).total_seconds()
    future = seconds >= 0
    s = abs(seconds)
    for unit, size in (("day", 86400), ("hour", 3600), ("minute", 60)):
        if s >= size:
            n = int(s // size)
            text = f"{n} {unit}{'s' if n != 1 else ''}"
            break
    else:
        text = "less than a minute"
    return f"in {text}" if future else f"{text} ago"

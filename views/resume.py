"""Resume Builder: form -> markdown -> save to MySQL -> download PDF."""
from datetime import date

import streamlit as st

from core import ai, services
from core.auth import require_user
from core.pdf import markdown_to_pdf
from core.ui import page_title

user = require_user()
ss = st.session_state

SECTIONS = [  # (entry type, form key, markdown heading)
    ("Experience", "experience", "Work Experience"),
    ("Education", "education", "Education"),
    ("Project", "projects", "Projects"),
]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
YEARS = list(range(date.today().year + 6, 1969, -1))
TEXT_FIELDS = ["email", "mobile", "linkedin", "twitter", "summary", "skills"]


# ---------------------------------------------------------------- markdown
def entries_to_markdown(entries: list[dict], heading: str) -> str:
    if not entries:
        return ""
    blocks = []
    for e in entries:
        end = "Present" if e.get("current") else e.get("endDate", "")
        blocks.append(
            f"### {e['title']} @ {e['organization']}\n{e['startDate']} - {end}\n\n{e['description']}"
        )
    return f"## {heading}\n\n" + "\n\n".join(blocks)


def build_markdown(data: dict) -> str:
    contact = []
    if data["email"]:
        contact.append(f"📧 {data['email']}")
    if data["mobile"]:
        contact.append(f"📱 {data['mobile']}")
    if data["linkedin"]:
        contact.append(f"💼 [LinkedIn]({data['linkedin']})")
    if data["twitter"]:
        contact.append(f"🐦 [Twitter]({data['twitter']})")

    parts = [
        f"# {user.name}\n\n" + " | ".join(contact) if contact else "",
        f"## Professional Summary\n\n{data['summary']}" if data["summary"] else "",
        f"## Skills\n\n{data['skills']}" if data["skills"] else "",
    ]
    for _, key, heading in SECTIONS:
        parts.append(entries_to_markdown(data["entries"][key], heading))
    return "\n\n".join(p for p in parts if p)


def form_data_for_db(data: dict) -> dict:
    return {
        "contactInfo": {k: data[k] for k in ("email", "mobile", "linkedin", "twitter")},
        "summary": data["summary"],
        "skills": data["skills"],
        **{key: data["entries"][key] for _, key, _ in SECTIONS},
    }


# ---------------------------------------------------------------- state
# rs_data / resume_md are the "real" values; widgets copy into them on change,
# so nothing is lost when you switch pages.
if ss.get("rs_loaded_for") != user.id:
    saved = services.get_resume(user.id)
    form = (saved.form_data if saved else None) or {}
    contact = form.get("contactInfo", {})
    ss.rs_data = {
        "email": contact.get("email", user.email or ""),
        "mobile": contact.get("mobile", ""),
        "linkedin": contact.get("linkedin", ""),
        "twitter": contact.get("twitter", ""),
        "summary": form.get("summary", ""),
        "skills": form.get("skills", ""),
        "entries": {key: list(form.get(key, [])) for _, key, _ in SECTIONS},
    }
    form_md = build_markdown(ss.rs_data)
    ss.resume_md = saved.content if saved else form_md
    ss.rs_last_form_md = form_md
    ss.rs_loaded_for = user.id

# When the form changes, regenerate the markdown (same as the original app)
current_form_md = build_markdown(ss.rs_data)
if current_form_md != ss.rs_last_form_md:
    ss.resume_md = current_form_md
    ss.rs_last_form_md = current_form_md


def _sync(field: str, widget_key: str):
    ss.rs_data[field] = ss[widget_key]


def bound(widget, label: str, field: str, **kwargs):
    widget_key = f"_w_{field}"
    ss[widget_key] = ss.rs_data[field]
    widget(label, key=widget_key, on_change=_sync, args=(field, widget_key), **kwargs)


def _sync_md():
    ss.resume_md = ss["_w_md"]


@st.cache_data(show_spinner=False, max_entries=20)
def make_pdf(content: str) -> bytes:
    return markdown_to_pdf(content, title="Resume")


# ---------------------------------------------------------------- entry callbacks
def _new(t, f):
    return f"new_{t}_{f}"


def start_adding(t):
    ss[f"adding_{t}"] = True


def cancel_adding(t):
    ss[f"adding_{t}"] = False
    ss.pop(f"err_{t}", None)
    for f in ("title", "org", "sm", "sy", "em", "ey", "current", "desc"):
        ss.pop(_new(t, f), None)


def add_entry(t, key):
    title = (ss.get(_new(t, "title")) or "").strip()
    org = (ss.get(_new(t, "org")) or "").strip()
    sm, sy = ss.get(_new(t, "sm")), ss.get(_new(t, "sy"))
    em, ey = ss.get(_new(t, "em")), ss.get(_new(t, "ey"))
    current = bool(ss.get(_new(t, "current")))
    desc = (ss.get(_new(t, "desc")) or "").strip()

    errors = []
    if not title:
        errors.append("Title is required")
    if not org:
        errors.append("Organization is required")
    if not (sm and sy):
        errors.append("Start date is required")
    if not current and not (em and ey):
        errors.append("End date is required unless this is your current position")
    if not desc:
        errors.append("Description is required")
    if errors:
        ss[f"err_{t}"] = errors
        return

    ss.rs_data["entries"][key].append(
        {
            "title": title,
            "organization": org,
            "startDate": f"{sm} {sy}",
            "endDate": "" if current else f"{em} {ey}",
            "description": desc,
            "current": current,
        }
    )
    cancel_adding(t)


def delete_entry(key, index):
    ss.rs_data["entries"][key].pop(index)


def improve(t):
    text = (ss.get(_new(t, "desc")) or "").strip()
    if not text:
        ss[f"err_{t}"] = ["Please enter a description first"]
        return
    try:
        ss[_new(t, "desc")] = ai.improve_resume_text(text, t.lower(), user.industry)
        ss[f"ok_{t}"] = "Description improved successfully!"
        ss.pop(f"err_{t}", None)
    except ai.AIError as exc:
        ss[f"err_{t}"] = [f"Failed to improve description: {exc}"]


def entry_section(t: str, key: str):
    for i, e in enumerate(ss.rs_data["entries"][key]):
        with st.container(border=True):
            c1, c2 = st.columns([8, 1])
            c1.markdown(f"**{e['title']} @ {e['organization']}**")
            c2.button(
                "Delete",
                icon=":material/close:",
                key=f"del_{key}_{i}",
                on_click=delete_entry,
                args=(key, i),
                type="tertiary",
            )
            end = "Present" if e.get("current") else e.get("endDate", "")
            st.caption(f"{e['startDate']} - {end}")
            st.write(e["description"])

    if ss.get(f"adding_{t}"):
        with st.container(border=True):
            st.markdown(f"**Add {t}**")
            c1, c2 = st.columns(2)
            c1.text_input("Title/Position", key=_new(t, "title"))
            c2.text_input("Organization/Company", key=_new(t, "org"))

            current = st.checkbox(f"Current {t}", key=_new(t, "current"))
            c1, c2, c3, c4 = st.columns(4)
            c1.selectbox("Start month", MONTHS, index=None, key=_new(t, "sm"))
            c2.selectbox("Start year", YEARS, index=None, key=_new(t, "sy"))
            c3.selectbox("End month", MONTHS, index=None, key=_new(t, "em"), disabled=current)
            c4.selectbox("End year", YEARS, index=None, key=_new(t, "ey"), disabled=current)

            st.text_area(
                "Description",
                key=_new(t, "desc"),
                height=130,
                placeholder=f"Description of your {t.lower()}",
            )
            st.button(
                "Improve with AI",
                icon=":material/auto_awesome:",
                key=f"imp_{t}",
                on_click=improve,
                args=(t,),
                type="tertiary",
            )
            if ss.get(f"ok_{t}"):
                st.success(ss.pop(f"ok_{t}"))
            for err in ss.get(f"err_{t}", []):
                st.error(err)

            b1, b2, _ = st.columns([1, 1, 3])
            b1.button("Cancel", key=f"cancel_{t}", on_click=cancel_adding, args=(t,), width="stretch")
            b2.button(
                "Add Entry",
                key=f"add_{t}",
                type="primary",
                icon=":material/add:",
                on_click=add_entry,
                args=(t, key),
                width="stretch",
            )
    else:
        st.button(
            f"Add {t}",
            key=f"start_{t}",
            icon=":material/add_circle:",
            on_click=start_adding,
            args=(t,),
            width="stretch",
        )


# ---------------------------------------------------------------- page
head, actions = st.columns([3, 2], vertical_alignment="center")
with head:
    page_title("Resume Builder")
with actions:
    a1, a2, a3 = st.columns(3)
    if a1.button("Save", icon=":material/save:", type="primary", width="stretch"):
        if not ss.resume_md.strip():
            st.error("Resume is empty. Fill in the form first.")
        else:
            try:
                services.save_resume(user.id, ss.resume_md, form_data_for_db(ss.rs_data))
                st.toast("Resume saved successfully!", icon="✅")
            except Exception as exc:
                st.error(f"Failed to save resume: {exc}")
    a2.download_button(
        "PDF",
        data=make_pdf(ss.resume_md) if ss.resume_md.strip() else b"",
        file_name="resume.pdf",
        mime="application/pdf",
        icon=":material/download:",
        disabled=not ss.resume_md.strip(),
        width="stretch",
    )
    a3.download_button(
        "Markdown",
        data=ss.resume_md or "",
        file_name="resume.md",
        mime="text/markdown",
        icon=":material/download:",
        disabled=not ss.resume_md.strip(),
        width="stretch",
    )

tab_form, tab_md = st.tabs(["Form", "Markdown"])

with tab_form:
    st.markdown("#### Contact Information")
    with st.container(border=True):
        c1, c2 = st.columns(2)
        with c1:
            bound(st.text_input, "Email", "email", placeholder="your@email.com")
            bound(st.text_input, "LinkedIn URL", "linkedin", placeholder="https://linkedin.com/in/your-profile")
        with c2:
            bound(st.text_input, "Mobile Number", "mobile", placeholder="+91 98765 43210")
            bound(st.text_input, "Twitter/X Profile", "twitter", placeholder="https://twitter.com/your-handle")

    st.markdown("#### Professional Summary")
    bound(
        st.text_area,
        "Professional Summary",
        "summary",
        height=130,
        placeholder="Write a compelling professional summary...",
        label_visibility="collapsed",
    )

    st.markdown("#### Skills")
    bound(
        st.text_area,
        "Skills",
        "skills",
        height=110,
        placeholder="List your key skills...",
        label_visibility="collapsed",
    )

    for t, key, heading in SECTIONS:
        st.markdown(f"#### {heading}")
        entry_section(t, key)

with tab_md:
    mode = st.radio("View", ["Preview", "Edit"], horizontal=True, label_visibility="collapsed")
    if mode == "Edit":
        st.warning("You will lose edited markdown if you update the form data.", icon="⚠️")
        ss["_w_md"] = ss.resume_md
        st.text_area("Resume markdown", key="_w_md", height=650, on_change=_sync_md,
                     label_visibility="collapsed")
    else:
        with st.container(border=True):
            if ss.resume_md.strip():
                st.markdown(ss.resume_md)
            else:
                st.info("Your resume preview will appear here once you fill in the form.")

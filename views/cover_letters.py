"""AI Cover Letters: list, create, view/edit, download, delete."""
import streamlit as st

from core import services
from core.ai import AIError
from core.auth import require_user
from core.pdf import markdown_to_pdf
from core.ui import fmt_date, page_title

user = require_user()
ss = st.session_state
ss.setdefault("cl_view", None)  # None = list, "new" = create form, otherwise a letter id


def go(view):
    ss.cl_view = view


@st.dialog("Are you absolutely sure?")
def confirm_delete(letter_id: str, label: str):
    st.write(
        f"This will permanently delete your cover letter for **{label}**. "
        "This action cannot be undone."
    )
    c1, c2 = st.columns(2)
    if c1.button("Cancel", width="stretch"):
        st.rerun()
    if c2.button("Delete", type="primary", width="stretch"):
        services.delete_cover_letter(user.id, letter_id)
        ss.cl_view = None
        ss["flash"] = "Cover letter deleted successfully!"
        st.rerun()


# ======================================================== create new
if ss.cl_view == "new":
    st.button("Back to Cover Letters", icon=":material/arrow_back:", type="tertiary",
              on_click=go, args=(None,))
    page_title("Create Cover Letter", "Generate a tailored cover letter for your job application")

    with st.container(border=True):
        st.markdown("#### Job Details")
        st.caption("Provide information about the position you're applying for")
        with st.form("cover_letter_form"):
            c1, c2 = st.columns(2)
            company = c1.text_input("Company Name", placeholder="Enter company name")
            job_title = c2.text_input("Job Title", placeholder="Enter job title")
            job_desc = st.text_area(
                "Job Description", height=220, placeholder="Paste the job description here"
            )
            submitted = st.form_submit_button("Generate Cover Letter", type="primary")

    if submitted:
        errors = []
        if not company.strip():
            errors.append("Company name is required")
        if not job_title.strip():
            errors.append("Job title is required")
        if not job_desc.strip():
            errors.append("Job description is required")
        for e in errors:
            st.error(e)
        if not errors:
            try:
                with st.spinner("Generating your cover letter with AI..."):
                    letter = services.create_cover_letter(
                        user, company.strip(), job_title.strip(), job_desc.strip()
                    )
            except AIError as exc:
                st.error(f"Failed to generate cover letter: {exc}")
            else:
                ss.cl_view = letter.id
                ss["flash"] = "Cover letter generated successfully!"
                st.rerun()

# ======================================================== view one letter
elif ss.cl_view:
    letters = {l.id: l for l in services.get_cover_letters(user.id)}
    letter = letters.get(ss.cl_view)
    st.button("Back to Cover Letters", icon=":material/arrow_back:", type="tertiary",
              on_click=go, args=(None,))
    if letter is None:
        st.error("Cover letter not found.")
        st.stop()

    page_title(f"{letter.job_title} at {letter.company_name}")

    c1, c2, c3, _ = st.columns([1, 1, 1, 3])
    c1.download_button("PDF", markdown_to_pdf(letter.content, "Cover Letter"),
                       file_name=f"cover-letter-{letter.company_name}.pdf",
                       mime="application/pdf", icon=":material/download:", width="stretch")
    c2.download_button("Markdown", letter.content,
                       file_name=f"cover-letter-{letter.company_name}.md",
                       mime="text/markdown", icon=":material/download:", width="stretch")
    if c3.button("Delete", icon=":material/delete:", width="stretch"):
        confirm_delete(letter.id, f"{letter.job_title} at {letter.company_name}")

    tab_preview, tab_edit = st.tabs(["Preview", "Edit"])
    with tab_preview:
        with st.container(border=True):
            st.markdown(letter.content)
    with tab_edit:
        with st.form(f"edit_{letter.id}"):
            new_content = st.text_area("Cover letter (markdown)", letter.content, height=550)
            if st.form_submit_button("Save changes", type="primary"):
                services.update_cover_letter(user.id, letter.id, new_content)
                ss["flash"] = "Cover letter updated!"
                st.rerun()

# ======================================================== list
else:
    head, btn = st.columns([4, 1], vertical_alignment="center")
    with head:
        page_title("My Cover Letters")
    btn.button("Create New", icon=":material/add:", type="primary", width="stretch",
               on_click=go, args=("new",))

    letters = services.get_cover_letters(user.id)
    if not letters:
        with st.container(border=True):
            st.markdown("#### No Cover Letters Yet")
            st.caption("Create your first cover letter to get started")
    for letter in letters:
        with st.container(border=True):
            c1, c2, c3 = st.columns([6, 1, 1], vertical_alignment="center")
            c1.markdown(f"#### {letter.job_title} at {letter.company_name}")
            c1.caption(f"Created {fmt_date(letter.created_at, '%B %d, %Y')}")
            c2.button("View", key=f"view_{letter.id}", icon=":material/visibility:",
                      on_click=go, args=(letter.id,), width="stretch")
            if c3.button("Delete", key=f"del_{letter.id}", icon=":material/delete:",
                         width="stretch"):
                confirm_delete(letter.id, f"{letter.job_title} at {letter.company_name}")
            if letter.job_description:
                desc = letter.job_description
                st.caption(desc[:250] + ("..." if len(desc) > 250 else ""))

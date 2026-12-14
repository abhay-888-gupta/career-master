"""Onboarding / profile: industry, specialization, experience, skills, bio."""
import streamlit as st

from core import services
from core.ai import AIError
from core.auth import is_onboarded, require_user
from core.data import INDUSTRIES, industry_by_id, make_industry_key, split_industry_key
from core.ui import page_title

user = require_user()
editing = is_onboarded(user)

_, mid, _ = st.columns([1, 2, 1])
with mid:
    if editing:
        page_title("My Profile", "Update your details to refresh your personalized insights.")
    else:
        page_title(
            "Complete Your Profile",
            "Select your industry to get personalized career insights and recommendations.",
        )

    saved_ind, saved_sub = split_industry_key(user.industry)
    ids = [i["id"] for i in INDUSTRIES]

    with st.container(border=True):
        # Outside a form so the specialization list updates when the industry changes
        industry_id = st.selectbox(
            "Industry",
            ids,
            index=ids.index(saved_ind) if saved_ind in ids else None,
            format_func=lambda i: industry_by_id(i)["name"],
            placeholder="Select an industry",
        )

        sub_industry = None
        if industry_id:
            subs = industry_by_id(industry_id)["subIndustries"]
            sub_industry = st.selectbox(
                "Specialization",
                subs,
                index=subs.index(saved_sub) if saved_sub in subs else None,
                placeholder="Select your specialization",
                key=f"sub_{industry_id}",
            )

        experience = st.number_input(
            "Years of Experience",
            min_value=0,
            max_value=50,
            step=1,
            value=int(user.experience or 0),
        )
        skills_text = st.text_input(
            "Skills",
            value=", ".join(user.skills or []),
            placeholder="e.g., Python, JavaScript, Project Management",
            help="Separate multiple skills with commas",
        )
        bio = st.text_area(
            "Professional Bio",
            value=user.bio or "",
            max_chars=500,
            height=130,
            placeholder="Tell us about your professional background...",
        )

        clicked = st.button(
            "Save Profile" if editing else "Complete Profile",
            type="primary",
            width="stretch",
        )

    if clicked:
        if not industry_id:
            st.error("Please select an industry")
        elif not sub_industry:
            st.error("Please select a specialization")
        else:
            skills = [s.strip() for s in skills_text.split(",") if s.strip()]
            industry_key = make_industry_key(industry_id, sub_industry)
            try:
                with st.spinner("Saving profile and generating industry insights with AI..."):
                    services.update_profile(user.id, industry_key, int(experience), bio, skills)
            except AIError as exc:
                st.error(f"Failed to update profile: {exc}")
            except Exception as exc:
                st.error(f"Failed to update profile: {exc}")
            else:
                st.session_state["flash"] = "Profile saved successfully!"
                st.session_state["goto"] = "views/dashboard.py"
                st.rerun()

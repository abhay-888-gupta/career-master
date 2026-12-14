"""Industry Insights dashboard."""
import plotly.graph_objects as go
import streamlit as st

from core import services
from core.ai import AIError
from core.auth import require_user
from core.data import pretty_industry
from core.ui import badges, fmt_date, humanize_until, page_title

user = require_user()

page_title("Industry Insights", pretty_industry(user.industry))

try:
    with st.spinner("Loading industry insights..."):
        insights, warning = services.get_industry_insights(user)
except AIError as exc:
    st.error(f"Couldn't generate industry insights: {exc}")
    st.stop()

if warning:
    st.warning(warning)

top_l, top_r = st.columns([4, 1])
top_l.markdown(
    badges([f"Last updated: {fmt_date(insights.last_updated)}"], outline=True),
    unsafe_allow_html=True,
)
if top_r.button("Refresh now", icon=":material/refresh:", width="stretch"):
    try:
        with st.spinner("Asking AI for fresh insights..."):
            services.force_refresh_insights(user)
        st.rerun()
    except AIError as exc:
        st.error(str(exc))

# ---------------- Market overview cards ----------------
OUTLOOK = {"positive": ("📈", "green"), "neutral": ("📊", "orange"), "negative": ("📉", "red")}
DEMAND = {"high": "#22c55e", "medium": "#eab308", "low": "#ef4444"}

icon, color = OUTLOOK.get(insights.market_outlook.lower(), ("📊", "gray"))
demand_color = DEMAND.get(insights.demand_level.lower(), "#6b7280")

c1, c2, c3, c4 = st.columns(4)
with c1.container(border=True, height="stretch"):
    st.caption(f"Market Outlook {icon}")
    st.markdown(f"## :{color}[{insights.market_outlook}]")
    st.caption(f"Next update {humanize_until(insights.next_update)}")

with c2.container(border=True, height="stretch"):
    st.caption("Industry Growth 🚀")
    st.markdown(f"## {insights.growth_rate:.1f}%")
    st.progress(min(max(insights.growth_rate, 0.0), 100.0) / 100)

with c3.container(border=True, height="stretch"):
    st.caption("Demand Level 💼")
    st.markdown(f"## {insights.demand_level}")
    st.markdown(
        f'<div class="cm-bar" style="background:{demand_color}"></div>', unsafe_allow_html=True
    )

with c4.container(border=True, height="stretch"):
    st.caption("Top Skills 🧠")
    st.markdown(badges(insights.top_skills), unsafe_allow_html=True)

# ---------------- Salary chart ----------------
with st.container(border=True):
    st.markdown("#### Salary Ranges by Role")
    st.caption("Displaying minimum, median, and maximum salaries (in thousands)")
    ranges = insights.salary_ranges or []
    if ranges:
        roles = [r["role"] for r in ranges]
        fig = go.Figure()
        for key, label, shade in (
            ("min", "Min Salary (K)", "#94a3b8"),
            ("median", "Median Salary (K)", "#2dd4bf"),
            ("max", "Max Salary (K)", "#6366f1"),
        ):
            fig.add_bar(
                name=label,
                x=roles,
                y=[round(r[key] / 1000, 1) for r in ranges],
                marker_color=shade,
                hovertemplate="%{x}<br>" + label + ": %{y}K<extra></extra>",
            )
        fig.update_layout(
            barmode="group",
            height=420,
            margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h", y=1.08),
            yaxis_title="Salary (K)",
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        locations = sorted({r.get("location") for r in ranges if r.get("location")})
        if locations:
            st.caption("Location: " + ", ".join(locations))
    else:
        st.info("No salary data available.")

# ---------------- Trends & recommended skills ----------------
l, r = st.columns(2)
with l.container(border=True, height="stretch"):
    st.markdown("#### Key Industry Trends")
    st.caption("Current trends shaping the industry")
    for trend in insights.key_trends:
        st.markdown(f"- {trend}")

with r.container(border=True, height="stretch"):
    st.markdown("#### Recommended Skills")
    st.caption("Skills to consider developing")
    st.markdown(badges(insights.recommended_skills, outline=True), unsafe_allow_html=True)

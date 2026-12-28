
import json
import html
from pathlib import Path
from datetime import datetime

import streamlit as st
import pandas as pd
import altair as alt


# ============================================================
# 1. CONFIGURATION
# ============================================================

APP_ROOT = Path(__file__).resolve().parent.parent
HISTORY_FILE = APP_ROOT / "search_history.json"


# ============================================================
# 2. HISTORY AND DATA HELPERS
# ============================================================

def load_dashboard_history():

    if not HISTORY_FILE.exists():
        return []

    try:
        with HISTORY_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        return []


def get_sources(record):

    sources = record.get("sources", [])

    if isinstance(sources, list):
        return sources

    if isinstance(sources, str) and sources:
        return [sources]

    return []


def get_quality(record):

    value = record.get("quality_score")

    if value is None:
        return None

    try:
        score = float(value)

        if 0 <= score <= 10:
            return score

    except (ValueError, TypeError):
        pass

    return None


def get_query(record):

    return str(
        record.get("query")
        or record.get("topic")
        or "Untitled research"
    )


def render_html(content):
    st.html(content)
    

# ============================================================
# 3. PREMIUM DASHBOARD CSS
# ============================================================

def inject_dashboard_styles():

    st.markdown(
        """
        <style>

        /* GLOBAL */

        .stApp {
            background:
                radial-gradient(
                    circle at 85% 0%,
                    rgba(126, 34, 206, 0.15),
                    transparent 32%
                ),
                radial-gradient(
                    circle at 5% 55%,
                    rgba(91, 33, 182, 0.08),
                    transparent 30%
                ),
                #080810 !important;

            color: #F5F3FF;
        }

        .block-container {
            max-width: 1500px;
            padding-top: 2rem;
            padding-bottom: 4rem;
        }

        [data-testid="stSidebarNav"] {
            display: none !important;
        }

        [data-testid="stHeader"] {
            background: transparent !important;
        }

        /* TYPOGRAPHY */

        h1, h2, h3, h4 {
            color: #F8F7FF !important;
        }

        /* HERO */

        .premium-hero {
            position: relative;
            overflow: hidden;

            padding: 45px;
            margin-bottom: 30px;

            border-radius: 24px;

            border: 1px solid rgba(168,85,247,0.32);

            background:
                radial-gradient(
                    circle at 90% 15%,
                    rgba(147,51,234,0.30),
                    transparent 35%
                ),
                linear-gradient(
                    120deg,
                    #15101F,
                    #160D25 55%,
                    #241039
                );

            box-shadow:
                0 20px 65px rgba(0,0,0,0.35),
                inset 0 1px 0 rgba(255,255,255,0.05);
        }

        .hero-eyebrow {
            color: #C084FC;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 3px;
            margin-bottom: 18px;
        }

        .hero-title {
            color: #FFFFFF;
            font-size: clamp(34px, 4vw, 56px);
            font-weight: 800;
            letter-spacing: -2px;
            line-height: 1.15;
        }

        .hero-title span {
            background: linear-gradient(
                90deg,
                #FFFFFF,
                #D8B4FE,
                #A855F7
            );

            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }

        .hero-description {
            color: #B7A9C9;
            font-size: 15px;
            line-height: 1.8;
            max-width: 680px;
            margin-top: 18px;
        }

        .hero-footer {
            color: #C4B5FD;
            font-size: 11px;
            font-weight: 750;
            letter-spacing: 1px;
            margin-top: 27px;
        }

        /* SECTION HEADINGS */

        .section-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            margin-top: 34px;
            margin-bottom: 18px;
        }

        .section-title {
            color: #F5F3FF;
            font-size: 21px;
            font-weight: 750;
        }

        .section-caption {
            color: #91869F;
            font-size: 12px;
            margin-top: 5px;
        }

        .section-tag {
            color: #C4B5FD;
            font-size: 10px;
            font-weight: 750;
            letter-spacing: 1px;
            padding: 8px 12px;
            border: 1px solid #49345D;
            border-radius: 20px;
            background: rgba(168,85,247,0.08);
        }

        /* KPI CARDS */

        .kpi-card {
            position: relative;
            overflow: hidden;

            min-height: 155px;
            padding: 22px;

            border-radius: 17px;
            border: 1px solid #30233D;

            background: linear-gradient(
                145deg,
                #1B1626,
                #100D18
            );

            box-shadow: 0 10px 30px rgba(0,0,0,0.20);
        }

        .kpi-card:before {
            content: "";
            position: absolute;
            height: 2px;
            left: 0;
            right: 0;
            top: 0;

            background: linear-gradient(
                90deg,
                transparent,
                #A855F7,
                transparent
            );
        }

        .kpi-icon {
            float: right;
            color: #C084FC;
            font-size: 20px;
        }

        .kpi-label {
            color: #A99BB9;
            font-size: 10px;
            font-weight: 750;
            letter-spacing: 1px;
        }

        .kpi-value {
            color: #FFFFFF;
            font-size: 34px;
            font-weight: 800;
            margin-top: 18px;
        }

        .kpi-note {
            color: #A78BFA;
            font-size: 11px;
            margin-top: 6px;
        }

        /* PANELS */

        .glass-panel {
            padding: 23px;

            border: 1px solid #30233D;
            border-radius: 18px;

            background: linear-gradient(
                145deg,
                #181422,
                #100E17
            );

            box-shadow: 0 12px 35px rgba(0,0,0,0.18);

            min-height: 100%;
        }

        .panel-heading {
            color: #F3E8FF;
            font-size: 15px;
            font-weight: 750;
        }

        .panel-subheading {
            color: #91869F;
            font-size: 11px;
            margin-top: 5px;
            margin-bottom: 18px;
        }

        .summary-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 10px;

            padding: 15px 0;
            border-bottom: 1px solid rgba(255,255,255,0.06);
        }

        .summary-label {
            color: #A99BB9;
            font-size: 12px;
        }

        .summary-value {
            color: #E9D5FF;
            font-size: 15px;
            font-weight: 750;
        }

        /* CHART CONTAINER */

        .chart-panel {
            padding: 23px;

            border: 1px solid #30233D;
            border-radius: 18px;

            background: linear-gradient(
                145deg,
                #181422,
                #100E17
            );

            box-shadow: 0 12px 35px rgba(0,0,0,0.18);
        }

        /* RECENT ACTIVITY */

        .activity-card {
            padding: 17px 19px;
            margin-bottom: 11px;

            border-radius: 14px;
            border: 1px solid #30233D;

            background: #171320;
        }

        .activity-title {
            color: #F3E8FF;
            font-size: 13px;
            font-weight: 700;
            overflow-wrap: anywhere;
        }

        .activity-meta {
            color: #94869F;
            font-size: 11px;
            margin-top: 8px;
        }

        .activity-score {
            color: #D8B4FE;
            font-size: 10px;
            font-weight: 750;
            padding: 5px 9px;
            border-radius: 15px;
            background: rgba(168,85,247,0.12);
        }

        /* TECHNOLOGY */

        .tech-card {
            padding: 20px;
            min-height: 112px;

            border-radius: 15px;
            border: 1px solid #30233D;

            background: linear-gradient(
                145deg,
                #1C1728,
                #100E18
            );
        }

        .tech-name {
            color: #F3E8FF;
            font-size: 14px;
            font-weight: 750;
        }

        .tech-description {
            color: #978AA5;
            font-size: 11px;
            line-height: 1.6;
            margin-top: 8px;
        }

        /* EMPTY STATE */

        .empty-state {
            padding: 28px;
            text-align: center;

            border: 1px dashed #49345D;
            border-radius: 15px;

            background: rgba(168,85,247,0.035);

            color: #A99BB9;
            font-size: 12px;
            line-height: 1.8;
        }

        /* BUTTONS */

        div.stButton > button {
            width: 100%;
            min-height: 44px;

            border-radius: 11px;
            border: 1px solid #7136A5;

            background: linear-gradient(
                105deg,
                #7025AE,
                #813BE0
            );

            color: #FFFFFF;
            font-size: 12px;
            font-weight: 750;

            transition: 0.2s ease;
        }

        div.stButton > button:hover {
            border-color: #D8B4FE;
            background: #A855F7;
            color: #FFFFFF;

            box-shadow: 0 0 22px rgba(168,85,247,0.25);
        }

        /* FOOTER */

        .dashboard-footer {
            margin-top: 45px;
            padding-top: 22px;

            border-top: 1px solid #292033;

            color: #71677E;
            font-size: 10px;
            text-align: center;
            letter-spacing: 1px;
        }

        @media (max-width: 850px) {

            .premium-hero {
                padding: 27px;
            }

            .hero-title {
                font-size: 35px;
            }

            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }
        }

        </style>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# 4. NAVIGATION
# ============================================================

def navigate_to(page_path):

    page_mapping = {
        "pages/new_research.py": "New Research",
        "pages/truth_engine.py": "Truth Engine",
        "pages/knowledge_graph.py": "Knowledge Graph",
        "pages/research_gaps.py": "Research Gaps",
        "pages/research_history.py": "Research History"
    }

    target_page = page_mapping.get(page_path)

    if target_page:
        st.session_state.current_page = target_page
        st.rerun()

# ============================================================
# 5. RESEARCH QUALITY CHART - ALTAIR
# ============================================================

def build_quality_chart(scores):

    visible_scores = scores[-10:]

    chart_data = pd.DataFrame({
        "Report": [
            f"Report {index + 1}"
            for index in range(len(visible_scores))
        ],
        "Quality Score": visible_scores
    })

    base = alt.Chart(chart_data).encode(
        x=alt.X(
            "Report:N",
            title=None,
            axis=alt.Axis(
                labelColor="#B9A9CA",
                labelFontSize=11,
                tickColor="#30233D",
                domainColor="#30233D",
                grid=False
            )
        ),
        y=alt.Y(
            "Quality Score:Q",
            title=None,
            scale=alt.Scale(domain=[0, 10]),
            axis=alt.Axis(
                labelColor="#B9A9CA",
                labelFontSize=11,
                gridColor="#30233D",
                domain=False,
                tickColor="#30233D"
            )
        ),
        tooltip=[
            alt.Tooltip("Report:N"),
            alt.Tooltip(
                "Quality Score:Q",
                format=".1f"
            )
        ]
    )

    line = base.mark_line(
        color="#A855F7",
        strokeWidth=3,
        point=alt.OverlayMarkDef(
            filled=True,
            fill="#C084FC",
            stroke="#FFFFFF",
            strokeWidth=1,
            size=100
        )
    )

    points = base.mark_circle(
        color="#C084FC",
        size=95,
        stroke="#FFFFFF",
        strokeWidth=1
    )

    chart = (
        (line + points)
        .properties(
            height=280,
            background="transparent"
        )
        .configure(
            background="transparent",
            font="Arial"
        )
        .configure_view(
            strokeOpacity=0
        )
    )

    return chart


# ============================================================
# 6. MAIN DASHBOARD
# ============================================================

def render_home():

    inject_dashboard_styles()

    # ---------------- LOAD REAL DATA ----------------

    records = [
        record
        for record in load_dashboard_history()
        if isinstance(record, dict)
    ]

    total_research = len(records)

    quality_scores = [
        score
        for record in records
        if (score := get_quality(record)) is not None
    ]

    total_sources = sum(
        len(get_sources(record))
        for record in records
    )

    average_quality = (
        sum(quality_scores) / len(quality_scores)
        if quality_scores else 0
    )

    average_sources = (
        total_sources / total_research
        if total_research else 0
    )

    today = datetime.now().strftime("%A, %d %B %Y")

    # ========================================================
    # HERO
    # ========================================================

    render_html(f"""
    <div class="premium-hero">

        <div class="hero-eyebrow">
            SMART RESEARCH ASSISTANT 2.0
        </div>

        <div class="hero-title">
            Intelligence starts<br>
            with <span>better research.</span>
        </div>

        <div class="hero-description">
            Your central intelligence workspace to investigate
            complex topics, evaluate evidence, discover hidden
            relationships and transform information into
            meaningful insights.
        </div>

        <div class="hero-footer">
            ◉ &nbsp; RESEARCH INTELLIGENCE
            &nbsp; • &nbsp;
            YOUR WORKSPACE
            &nbsp; • &nbsp;
            {html.escape(today)}
        </div>

    </div>
    """)

    # ========================================================
    # KPI OVERVIEW
    # ========================================================

    render_html("""
    <div class="section-header">
        <div>
            <div class="section-title">Workspace Overview</div>
            <div class="section-caption">
                A live snapshot of your research activity.
            </div>
        </div>

        <div class="section-tag">LIVE WORKSPACE DATA</div>
    </div>
    """)

    kpis = [
        (
            "RESEARCH REPORTS",
            f"{total_research:,}",
            "Total saved reports",
            "◈"
        ),
        (
            "SOURCES ANALYZED",
            f"{total_sources:,}",
            "Sources in saved reports",
            "◎"
        ),
        (
            "AVERAGE QUALITY",
            f"{average_quality:.1f}/10" if quality_scores else "N/A",
            "Average evaluated score",
            "✦"
        ),
        (
            "SCORED REPORTS",
            f"{len(quality_scores):,}",
            "Reports with evaluations",
            "◇"
        )
    ]

    columns = st.columns(4, gap="medium")

    for column, item in zip(columns, kpis):

        label, value, note, icon = item

        with column:

            render_html(f"""
            <div class="kpi-card">
                <div class="kpi-icon">{icon}</div>
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-note">{note}</div>
            </div>
            """)

    # ========================================================
    # RESEARCH ANALYTICS
    # ========================================================

    render_html("""
    <div class="section-header">
        <div>
            <div class="section-title">Research Intelligence</div>
            <div class="section-caption">
                Understand your research output and evaluation performance.
            </div>
        </div>

        <div class="section-tag">ANALYTICS</div>
    </div>
    """)

    chart_col, summary_col = st.columns(
        [1.65, 1],
        gap="medium"
    )

    with chart_col:

        if quality_scores:

            render_html("""
            <div class="chart-panel">
                <div class="panel-heading">
                    Research Quality Trend
                </div>
                <div class="panel-subheading">
                    Quality scores across your latest evaluated reports.
                </div>
            """)

            chart = build_quality_chart(quality_scores)

            st.altair_chart(
                chart,
                use_container_width=True,
                theme=None
            )

            render_html("</div>")

        else:

            render_html("""
            <div class="chart-panel">
                <div class="panel-heading">
                    Research Quality Trend
                </div>
                <div class="panel-subheading">
                    Quality scores across your saved reports.
                </div>

                <div class="empty-state">
                    ◈<br>
                    <b>No quality analytics yet.</b><br>
                    Complete evaluated research reports to populate this chart.
                </div>
            </div>
            """)

    with summary_col:

        render_html(f"""
        <div class="glass-panel">

            <div class="panel-heading">
                Performance Summary
            </div>

            <div class="panel-subheading">
                Overview of saved research records.
            </div>

            <div class="summary-row">
                <div class="summary-label">Total reports</div>
                <div class="summary-value">{total_research}</div>
            </div>

            <div class="summary-row">
                <div class="summary-label">Evaluated reports</div>
                <div class="summary-value">{len(quality_scores)}</div>
            </div>

            <div class="summary-row">
                <div class="summary-label">Average quality</div>
                <div class="summary-value">
                    {f"{average_quality:.1f}/10" if quality_scores else "N/A"}
                </div>
            </div>

            <div class="summary-row">
                <div class="summary-label">Sources per report</div>
                <div class="summary-value">{average_sources:.1f}</div>
            </div>

        </div>
        """)

    # ========================================================
    # RECENT RESEARCH ACTIVITY
    # ========================================================

    render_html("""
    <div class="section-header">
        <div>
            <div class="section-title">Recent Research Activity</div>
            <div class="section-caption">
                Your latest saved investigations.
            </div>
        </div>

        <div class="section-tag">RECENT ACTIVITY</div>
    </div>
    """)

    if records:

        for record in reversed(records[-5:]):

            query = html.escape(get_query(record))
            sources = len(get_sources(record))
            score = get_quality(record)

            score_label = (
                f"{score:.1f}/10 QUALITY"
                if score is not None
                else "NOT EVALUATED"
            )

            render_html(f"""
            <div class="activity-card">

                <div class="activity-title">
                    {query}
                </div>

                <div class="activity-meta">
                    {sources} sources analyzed
                    &nbsp; • &nbsp;
                    <span class="activity-score">
                        {score_label}
                    </span>
                </div>

            </div>
            """)

    else:

        render_html("""
        <div class="empty-state">
            <b>Your research workspace is ready.</b><br>
            Start your first investigation to see your activity here.
        </div>
        """)

    # ========================================================
    # TECHNOLOGY ARCHITECTURE
    # ========================================================

    render_html("""
    <div class="section-header">
        <div>
            <div class="section-title">Technology Architecture</div>
            <div class="section-caption">
                Core technologies used by the research platform.
            </div>
        </div>

        <div class="section-tag">AI STACK</div>
    </div>
    """)

    technologies = [
        (
            "Groq AI",
            "LLM-powered research synthesis, reasoning and evaluation."
        ),
        (
            "Tavily Search",
            "Web research and evidence discovery."
        ),
        (
            "LangGraph",
            "Structured orchestration of the research workflow."
        )
    ]

    tech_columns = st.columns(3, gap="medium")

    for column, (name, description) in zip(
        tech_columns,
        technologies
    ):

        with column:

            render_html(f"""
            <div class="tech-card">
                <div class="tech-name">{name}</div>
                <div class="tech-description">
                    {description}
                </div>
            </div>
            """)

    # ========================================================
    # QUICK ACTIONS
    # ========================================================

    render_html("""
    <div class="section-header">
        <div>
            <div class="section-title">Intelligence Workspace</div>
            <div class="section-caption">
                Access your research tools.
            </div>
        </div>

        <div class="section-tag">QUICK ACCESS</div>
    </div>
    """)

    actions = [
        ("＋  New Research", "pages/new_research.py"),
        ("◈  Truth Engine", "pages/truth_engine.py"),
        ("◎  Knowledge Graph", "pages/knowledge_graph.py"),
        ("◇  Research Gaps", "pages/research_gaps.py")
    ]

    action_columns = st.columns(4, gap="medium")

    for index, (column, action) in enumerate(
        zip(action_columns, actions)
    ):

        label, page_path = action

        with column:

            if st.button(
                label,
                use_container_width=True,
                key=f"home_quick_action_{index}"
            ):

                navigate_to(page_path)

    history_col, empty_col = st.columns([1, 3])

    with history_col:

        if st.button(
            "View Research History",
            use_container_width=True,
            key="home_view_research_history"
        ):

            navigate_to("pages/research_history.py")

    # ========================================================
    # FOOTER
    # ========================================================

    render_html("""
    <div class="dashboard-footer">
        SMART RESEARCH ASSISTANT 2.0
        &nbsp; • &nbsp;
        INTELLIGENCE THROUGH EVIDENCE
    </div>
    """)

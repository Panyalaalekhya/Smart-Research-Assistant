
import streamlit as st


def render_sidebar():

    st.markdown(
        """
        <style>

        /* SIDEBAR BACKGROUND */
        section[data-testid="stSidebar"] {
            background: linear-gradient(
                180deg,
                #090711 0%,
                #100B1D 55%,
                #090711 100%
            );
            border-right: 1px solid rgba(168, 85, 247, 0.22);
        }

        /* SIDEBAR CONTENT */
        section[data-testid="stSidebar"] > div {
            padding: 2rem 1rem;
        }

        /* BRAND */
        .sidebar-brand {
            padding: 12px 8px 28px 8px;
        }

        .sidebar-brand-title {
            color: #F8FAFC;
            font-size: 25px;
            font-weight: 800;
            letter-spacing: -0.8px;
        }

        .sidebar-brand-subtitle {
            color: #A78BFA;
            font-size: 12px;
            letter-spacing: 1.2px;
            margin-top: 8px;
        }

        .sidebar-divider {
            height: 1px;
            background: linear-gradient(
                90deg,
                transparent,
                rgba(168, 85, 247, 0.5),
                transparent
            );
            margin: 12px 0 30px 0;
        }

        .sidebar-section {
            color: #A78BFA;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 2px;
            margin: 0 0 15px 8px;
        }

        /* NAVIGATION BUTTONS */
        section[data-testid="stSidebar"]
        [data-testid="stButton"] button {

            background: rgba(255, 255, 255, 0.025);
            color: #C4B5FD;
            border: 1px solid rgba(167, 139, 250, 0.12);
            border-radius: 11px;
            min-height: 46px;
            font-size: 14px;
            font-weight: 600;
            transition: all 0.2s ease;
        }

        /* HOVER EFFECT */
        section[data-testid="stSidebar"]
        [data-testid="stButton"] button:hover {

            background: rgba(139, 92, 246, 0.15);
            color: #FFFFFF;
            border: 1px solid rgba(168, 85, 247, 0.65);
            transform: translateX(3px);
        }

        /* ACTIVE PAGE */
        section[data-testid="stSidebar"]
        [data-testid="stButton"] button[kind="primary"] {

            background: linear-gradient(
                100deg,
                #6D28D9,
                #9333EA
            );
            color: #FFFFFF;
            border: 1px solid rgba(192, 132, 252, 0.8);
            box-shadow: 0 4px 18px rgba(124, 58, 237, 0.2);
        }

        .sidebar-footer {
            color: #786B91;
            font-size: 10px;
            text-align: center;
            letter-spacing: 1.2px;
            padding-top: 25px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    with st.sidebar:

        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="sidebar-brand-title">
                    🔍 Research AI
                </div>
                <div class="sidebar-brand-subtitle">
                    SMART RESEARCH ASSISTANT 2.0
                </div>
            </div>

            <div class="sidebar-divider"></div>

            <div class="sidebar-section">
                INTELLIGENCE WORKSPACE
            </div>
            """,
            unsafe_allow_html=True
        )

        pages = {
            "🏠  Home": "Home",
            "🔎  New Research": "New Research",
            "📚  Research History": "Research History",
            "🛡️  Truth Engine": "Truth Engine",
            "🕸️  Knowledge Graph": "Knowledge Graph",
            "🧩  Research Gaps": "Research Gaps",
            "⚙️  Settings": "Settings"
        }

        if "current_page" not in st.session_state:
            st.session_state.current_page = "Home"

        for label, page in pages.items():

            is_active = (
                st.session_state.current_page == page
            )

            if st.button(
                label,
                key=f"nav_{page}",
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):

                st.session_state.current_page = page
                st.rerun()

        st.markdown(
            """
            <div class="sidebar-divider"></div>

            <div class="sidebar-footer">
                POWERED BY GROQ · LANGGRAPH · TAVILY
            </div>
            """,
            unsafe_allow_html=True
        )

    return st.session_state.current_page


import streamlit as st


def render_settings():

    st.markdown(
        """
        <p style="color:#A78BFA; font-weight:600;">
            WORKSPACE CONFIGURATION
        </p>
        <h1>⚙️ Settings</h1>
        <p style="color:#94A3B8;">
            Manage your research workspace preferences.
        </p>
        """,
        unsafe_allow_html=True
    )

    # Default preferences
    default_settings = {
        "research_depth": "Standard Research",
        "max_sources": 5,
        "show_sources": True
    }

    # Initialize settings if not already available
    if "settings" not in st.session_state:
        st.session_state["settings"] = default_settings.copy()

    current_settings = st.session_state["settings"]

    st.markdown("---")

    st.markdown("### 🔎 Research Preferences")

    depth_options = [
        "Quick Research",
        "Standard Research",
        "Deep Research"
    ]

    saved_depth = current_settings.get(
        "research_depth",
        "Standard Research"
    )

    if saved_depth not in depth_options:
        saved_depth = "Standard Research"

    research_depth = st.selectbox(
        "Default research depth",
        depth_options,
        index=depth_options.index(saved_depth)
    )

    max_sources = st.slider(
        "Maximum sources per research",
        min_value=3,
        max_value=20,
        value=max(
            3,
            min(20, current_settings.get("max_sources", 5))
        )
    )

    show_sources = st.toggle(
        "Show research sources",
        value=current_settings.get("show_sources", True)
    )

    st.markdown("---")

    st.markdown("### 🤖 AI Configuration")

    st.info("AI Provider: Groq")
    st.info("Research Search Provider: Tavily")
    st.info("Workflow Orchestration: LangGraph")

    st.markdown("---")

    st.markdown("### 📋 Current Configuration")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Research Depth", research_depth)

    with col2:
        st.metric("Maximum Sources", max_sources)

    with col3:
        st.metric(
            "Source Visibility",
            "Enabled" if show_sources else "Disabled"
        )

    st.markdown("---")

    if st.button(
        "💾 Save Preferences",
        use_container_width=True,
        type="primary"
    ):

        st.session_state["settings"] = {
            "research_depth": research_depth,
            "max_sources": max_sources,
            "show_sources": show_sources
        }

        st.success("Your research preferences have been saved!")

    st.caption(
        "Preferences are currently stored for the active Streamlit session."
    )

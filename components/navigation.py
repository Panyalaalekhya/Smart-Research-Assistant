import streamlit as st


PAGES = {
    "🏠 Home": "Home",
    "🔎 New Research": "New Research",
    "📚 Research History": "Research History",
    "🛡️ Truth Engine": "Truth Engine",
    "🕸️ Knowledge Graph": "Knowledge Graph",
    "🧩 Research Gaps": "Research Gaps",
    "⚙️ Settings": "Settings"
}


def navigate_to(page):

    st.session_state.current_page = page
    st.rerun()


def get_current_page():

    if "current_page" not in st.session_state:
        st.session_state.current_page = "Home"

    return st.session_state.current_page
import streamlit as st

# Page configuration must come first
st.set_page_config(
    page_title="Smart Research Assistant 2.0",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import reusable components
from components.theme import load_theme
from components.sidebar import render_sidebar

# Import all pages
from pages.home import render_home
from pages.new_research import render_new_research
from pages.research_history import render_research_history
from pages.truth_engine import render_truth_engine
from pages.knowledge_graph import render_knowledge_graph
from pages.research_gaps import render_research_gaps
from pages.settings import render_settings


# Load premium theme
load_theme()


# Render navigation
current_page = render_sidebar()


# Display selected page
if current_page == "Home":

    render_home()

elif current_page == "New Research":

    render_new_research()

elif current_page == "Research History":

    render_research_history()

elif current_page == "Truth Engine":

    render_truth_engine()

elif current_page == "Knowledge Graph":

    render_knowledge_graph()

elif current_page == "Research Gaps":

    render_research_gaps()

elif current_page == "Settings":

    render_settings()
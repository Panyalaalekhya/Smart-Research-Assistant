import os
import streamlit as st


# Load API keys from Streamlit secrets
# without displaying or exposing their values.
def configure_api_keys():

    for key in ["GROQ_API_KEY", "TAVILY_API_KEY"]:

        try:
            value = st.secrets.get(key)
        except Exception:
            value = os.environ.get(key)

        if value:
            os.environ[key] = str(value)


configure_api_keys()


from agents.research_graph import research_agent


def run_research(
    query: str,
    depth: str = "Standard Research",
    focus: str = "General Overview",
    max_sources: int = 0
):

    initial_state = {

        "query": query,

        "research_depth": depth,
        "research_focus": focus,
        "max_sources": max_sources,

        "research_data": "",
        "sources": [],
        "source_details": [],

        "messages": [],

        "reflection": "",
        "quality_score": 0,
        "strengths": [],
        "weaknesses": [],
        "improvements": [],
        "verdict": "PENDING",

        "feedback": "",
        "is_complete": False,
        "attempts": 0
    }

    result = research_agent.invoke(initial_state)

    return {

        "query": result["query"],

        "answer": result["messages"][-1],

        "research_data": result["research_data"],

        "sources": result["sources"],

        "source_details": result["source_details"],

        "reflection": result["reflection"],

        "quality_score": result["quality_score"],

        "strengths": result["strengths"],

        "weaknesses": result["weaknesses"],

        "improvements": result["improvements"],

        "verdict": result["verdict"],

        "attempts": result["attempts"]
    }
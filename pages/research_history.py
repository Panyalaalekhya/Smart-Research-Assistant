import streamlit as st
import json
import os


HISTORY_FILE = "search_history.json"


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history = json.load(file)

        return history if isinstance(history, list) else []

    except (json.JSONDecodeError, OSError):
        return []


def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)


def render_research_history():

    st.markdown(
        """
        <p style="color:#A78BFA; font-weight:600;">
            YOUR RESEARCH LIBRARY
        </p>
        <h1>Research History</h1>
        <p style="color:#94A3B8;">
            Revisit your previous research reports, findings, and sources.
        </p>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    history = load_history()

    st.metric("Total Research Records", len(history))

    if not history:
        st.info("No research history found yet.")

    else:
        for index, item in enumerate(reversed(history), start=1):

            # Support older history entries that contain only a question
            if isinstance(item, str):
                item = {"query": item}

            query = item.get("query", "Untitled Research")

            with st.expander(f"Research {index}: {query}"):

                st.write("**Research Question**")
                st.write(query)

                if item.get("answer"):
                    st.markdown("---")
                    st.subheader("Research Report")
                    st.markdown(item["answer"])

                if item.get("quality_score") is not None:
                    st.metric(
                        "Quality Score",
                        f'{item["quality_score"]}/10'
                    )

                if item.get("verdict"):
                    st.write(
                        f'**Research Verdict:** {item["verdict"]}'
                    )

                if item.get("sources"):
                    st.markdown("---")
                    st.subheader("Research Sources")

                    for source in item["sources"]:
                        st.markdown(f"- [Open Source]({source})")

                if item.get("reflection"):
                    with st.expander("View Quality Evaluation"):
                        st.write(item["reflection"])

    st.markdown("---")

    if history:
        if st.button("🗑️ Clear Research History"):

            save_history([])

            st.success("Research history cleared.")
            st.rerun()
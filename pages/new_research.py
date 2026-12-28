
import streamlit as st

from agents.research_service import run_research
from pages.research_history import load_history, save_history


def render_new_research():

    # Load saved preferences
    settings = st.session_state.get("settings", {
        "research_depth": "Standard Research",
        "max_sources": 5,
        "show_sources": True
    })

    depth_options = [
        "Quick Research",
        "Standard Research",
        "Deep Research"
    ]

    default_depth = settings.get(
        "research_depth",
        "Standard Research"
    )

    if default_depth not in depth_options:
        default_depth = "Standard Research"

    max_sources = settings.get("max_sources", 5)
    show_sources = settings.get("show_sources", True)

    st.title("🔎 New Research")

    st.write(
        "Conduct AI-powered research with multiple sources, "
        "quality evaluation, and detailed insights."
    )

    st.divider()

    # Research Question
    query = st.text_area(
        "Enter your research question",
        placeholder="Example: What is the impact of Generative AI on cybersecurity?",
        height=120
    )

    # Research Configuration
    col1, col2 = st.columns(2)

    with col1:

        depth = st.selectbox(
            "Research Depth",
            depth_options,
            index=depth_options.index(default_depth)
        )

    with col2:

        focus = st.selectbox(
            "Research Focus",
            [
                "General Overview",
                "Technical Analysis",
                "Business Impact",
                "Future Trends",
                "Advantages and Disadvantages",
                "Security and Risks",
                "Academic Research"
            ]
        )

    st.caption(
        f"Settings: Maximum {max_sources} sources | "
        f"Source visibility: {'Enabled' if show_sources else 'Disabled'}"
    )

    st.divider()

    # Start Research
    if st.button(
        "🔎 Start Research",
        use_container_width=True,
        type="primary"
    ):

        if not query.strip():

            st.warning("Please enter a research question.")

        else:

            try:

                with st.spinner(
                    "AI agents are researching, analyzing evidence, and evaluating quality..."
                ):

                    result = run_research(
                        query=query.strip(),
                        depth=depth,
                        focus=focus,
                        max_sources=max_sources
                    )

                # Store latest research in session
                research_record = {
                    **result,
                    "depth": depth,
                    "focus": focus
                }

                st.session_state["latest_research"] = research_record

                # Automatically save research to history
                history = load_history()

                history.append({
                    "query": result["query"],
                    "answer": result["answer"],
                    "quality_score": result["quality_score"],
                    "verdict": result["verdict"],
                    "reflection": result["reflection"],
                    "sources": result["sources"],
                    "depth": depth,
                    "focus": focus
                })

                save_history(history)

                st.success(
                    "Research completed and saved to Research History!"
                )

            except Exception as error:

                st.error(f"Research failed: {error}")

    # Display Research Results
    result = st.session_state.get("latest_research")

    if result:

        st.divider()

        st.header("📊 Research Results")

        st.subheader("Research Question")
        st.write(result["query"])

        # Research Metrics
        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Quality Score",
                f'{result["quality_score"]}/10'
            )

        with col2:

            st.metric(
                "Sources Found",
                len(result["sources"])
            )

        with col3:

            st.metric(
                "Research Attempts",
                result["attempts"]
            )

        st.divider()

        # Research Report
        st.subheader("📄 Research Report")
        st.markdown(result["answer"])

        st.divider()

        # Quality Evaluation
        st.subheader("🧠 AI Quality Evaluation")

        if result["verdict"] == "COMPLETE":

            st.success("Research Quality: COMPLETE")

        else:

            st.warning("Research Quality: NEEDS IMPROVEMENT")

        st.write(result["reflection"])

        with st.expander("View Strengths"):

            for item in result["strengths"]:
                st.write(f"✅ {item}")

        with st.expander("View Weaknesses"):

            for item in result["weaknesses"]:
                st.write(f"⚠️ {item}")

        with st.expander("Suggested Improvements"):

            for item in result["improvements"]:
                st.write(f"💡 {item}")

        st.divider()

        # Research Sources
        if show_sources:

            st.subheader("🌐 Research Sources")

            for index, source in enumerate(
                result["source_details"],
                start=1
            ):

                with st.expander(
                    f'{index}. {source["title"]}'
                ):

                    st.write(source["content"])

                    st.markdown(
                        f'[Open Original Source]({source["url"]})'
                    )

        # Download Research Report
        report_text = f"""
SMART RESEARCH ASSISTANT
========================

Research Question:
{result["query"]}

Research Depth:
{result["depth"]}

Research Focus:
{result["focus"]}

Quality Score:
{result["quality_score"]}/10

Verdict:
{result["verdict"]}

RESEARCH REPORT
===============

{result["answer"]}

QUALITY EVALUATION
==================

{result["reflection"]}

SOURCES
=======

{chr(10).join(result["sources"])}
"""

        st.download_button(
            label="⬇️ Download Research Report",
            data=report_text,
            file_name="research_report.txt",
            mime="text/plain",
            use_container_width=True
        )

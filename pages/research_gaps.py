
import streamlit as st

from agents.research_gaps_service import analyze_research_gaps


def render_research_gaps():

    st.markdown(
        """
        <p style="color:#A78BFA; font-weight:600;">
            RESEARCH DISCOVERY
        </p>
        <h1>🧩 Research Gap Detective</h1>
        <p style="color:#94A3B8;">
            Discover unanswered questions, missing evidence
            and unexplored areas in your research.
        </p>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.markdown("### Investigate a research topic")

    topic = st.text_area(
        "Research topic",
        placeholder="Example: The limitations of Generative AI in education",
        height=120,
        label_visibility="collapsed"
    )

    if st.button("🔍 Detect Research Gaps", use_container_width=True):

        if not topic.strip():
            st.warning("Please enter a research topic.")

        else:
            with st.spinner("Searching research evidence and detecting gaps..."):

                try:
                    result = analyze_research_gaps(topic)

                    st.session_state["research_gap_result"] = result

                except Exception as e:
                    st.error(f"Research gap analysis failed: {e}")

    result = st.session_state.get("research_gap_result")

    if result:

        st.markdown("---")

        st.markdown("## 📊 Research Gap Analysis")

        st.markdown("### Research Summary")
        st.write(result.get("summary", "No summary available."))

        sections = [
            ("❓ Unanswered Questions", "unanswered_questions"),
            ("📉 Evidence Gaps", "evidence_gaps"),
            ("🔬 Unexplored Areas", "unexplored_areas"),
            ("⚖️ Contradictions", "contradictions"),
            ("💡 Future Research Opportunities", "future_opportunities"),
            ("🚀 Recommended Research Steps", "recommendations")
        ]

        for heading, key in sections:

            st.markdown(f"### {heading}")

            items = result.get(key, [])

            if items:
                for item in items:
                    st.markdown(f"- {item}")
            else:
                st.info("No findings identified in this category.")

        st.markdown("---")

        st.markdown("### 📚 Research Sources")

        sources = result.get("sources", [])

        if sources:
            for source in sources:
                title = source.get("title", "Research source")
                url = source.get("url", "")

                if url:
                    st.markdown(f"- [{title}]({url})")
        else:
            st.info("No sources available.")


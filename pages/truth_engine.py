import streamlit as st
from agents.truth_engine_service import verify_claim


def render_truth_engine():

    st.markdown(
        """
        <p style="color:#A78BFA; font-weight:600;">
            EVIDENCE INTELLIGENCE
        </p>
        <h1>🛡️ Research Truth Engine</h1>
        <p style="color:#94A3B8;">
            Examine research claims, evaluate evidence and identify
            conflicting information using AI-powered verification.
        </p>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.subheader("Analyze a Research Claim")

    claim = st.text_area(
        "Enter a claim to investigate",
        placeholder="Example: Artificial intelligence will transform healthcare by 2030.",
        height=120,
        label_visibility="collapsed"
    )

    if st.button(
        "🔍 Analyze Claim",
        use_container_width=True,
        type="primary"
    ):

        if not claim.strip():
            st.warning("Please enter a claim first.")

        else:
            try:
                with st.spinner(
                    "Collecting evidence and analyzing the claim..."
                ):

                    result = verify_claim(claim.strip())

                st.session_state["truth_engine_result"] = result

                st.success("Claim analysis completed!")

            except Exception as error:
                st.error(f"Claim verification failed: {error}")

    result = st.session_state.get("truth_engine_result")

    if result:

        st.markdown("---")
        st.subheader("📊 Verification Results")

        st.markdown("**Investigated Claim**")
        st.info(result["claim"])

        # Verdict
        verdict = result["verdict"]

        if verdict == "SUPPORTED":
            st.success("✓ CLAIM SUPPORTED")

        elif verdict == "DISPUTED":
            st.error("⚠ CLAIM DISPUTED")

        else:
            st.warning("? CLAIM UNVERIFIED")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Confidence Level", result["confidence"])

        with col2:
            st.metric("Sources Analyzed", len(result["sources"]))

        st.markdown("---")

        # Explanation
        st.subheader("🧠 AI Explanation")
        st.write(result["explanation"])

        # Supporting Evidence
        st.markdown("---")
        st.subheader("✓ Supporting Evidence")

        if result["supporting_evidence"]:
            for item in result["supporting_evidence"]:
                st.success(item)
        else:
            st.info("No supporting evidence identified.")

        # Contradicting Evidence
        st.markdown("---")
        st.subheader("⚠️ Contradicting Evidence")

        if result["contradicting_evidence"]:
            for item in result["contradicting_evidence"]:
                st.error(item)
        else:
            st.info("No contradicting evidence identified.")

        # Limitations
        st.markdown("---")
        st.subheader("🔎 Evidence Limitations")

        for item in result["limitations"]:
            st.warning(item)

        # Sources
        st.markdown("---")
        st.subheader("🌐 Sources")

        for index, source in enumerate(
            result["sources"],
            start=1
        ):

            with st.expander(
                f'{index}. {source["title"]}'
            ):

                st.write(source["content"])

                st.markdown(
                    f'[Open Original Source]({source["url"]})'
                )

        # Download verification report
        report = f"""
RESEARCH TRUTH ENGINE
=====================

CLAIM:
{result["claim"]}

VERDICT:
{result["verdict"]}

CONFIDENCE:
{result["confidence"]}

EXPLANATION:
{result["explanation"]}

SUPPORTING EVIDENCE:
{chr(10).join(result["supporting_evidence"])}

CONTRADICTING EVIDENCE:
{chr(10).join(result["contradicting_evidence"])}

LIMITATIONS:
{chr(10).join(result["limitations"])}

SOURCES:
{chr(10).join(source["url"] for source in result["sources"])}
"""

        st.download_button(
            "⬇️ Download Verification Report",
            data=report,
            file_name="truth_verification_report.txt",
            mime="text/plain",
            use_container_width=True
        )

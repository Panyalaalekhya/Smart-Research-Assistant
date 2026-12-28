import streamlit as st


def render_card(title, description, icon="✨", status=None):

    status_html = ""

    if status:
        status_html = f"""
        <p style="color:#22C55E; font-size:13px;">
            ● {status}
        </p>
        """

    st.markdown(
        f"""
        <div class="research-card">
            <div style="font-size:25px;">{icon}</div>

            <h3 style="margin-top:10px;">
                {title}
            </h3>

            <p>{description}</p>

            {status_html}
        </div>
        """,
        unsafe_allow_html=True
    )
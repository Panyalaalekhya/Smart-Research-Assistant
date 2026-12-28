import streamlit as st


def render_header(title, subtitle):

    st.markdown(
        f"""
        <div style="
            padding: 10px 0 20px 0;
            border-bottom: 1px solid rgba(148,163,184,0.15);
            margin-bottom: 25px;
        ">
            <h1 style="
                font-size: 32px;
                margin-bottom: 8px;
                color: #F8FAFC;
            ">
                {title}
            </h1>

            <p style="
                color: #94A3B8;
                font-size: 15px;
            ">
                {subtitle}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
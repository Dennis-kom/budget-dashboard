import streamlit as st

st.set_page_config(layout="wide")
st.markdown(
    """
    <style>
    /* יישור כל האפליקציה לימין */
    .main .block-container {
        direction: rtl;
        text-align: right;
    }

    /* */
    h1, h2, h3, p, span, label {
        text-align: right !important;
        direction: rtl !important;
    }

    /*  */
    [data-testid="stSidebar"] {
        direction: rtl;
        text-align: right;
    }
    </style>
    """,
    unsafe_allow_html=True
)


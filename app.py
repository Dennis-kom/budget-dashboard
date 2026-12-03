import streamlit as st


st.set_page_config(layout="wide")
st.markdown(
    """
    <style>
    /* יישור כל האפליקציה לימין */
    .main .block-container {
        direction: rtl;    import datetime
    import gspread
    from google.oauth2.service_account import Credentials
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

def check_password()-> bool:
    if "password_correct" not in st.session_state:
        st.session_state["password_correct"] = False

    if st.session_state["password_correct"]:
        return True

    st.title(" מערכת ניהול - כניסה מאובטחת")
    st.write("אנא הזן סיסמה")

    with st.form("login_form"):

        password = st.text_input("סיסמה:", type="password")
        submit_button = st.form_submit_button("התחבר")

        if submit_button:

            correct_password = st.secrets["auth_password"]

            if password == correct_password:
                st.session_state["password_correct"] = True

                st.rerun()
            else:
                st.error("❌ הסיסמה שגויה. אנא נסה שנית.")
                st.session_state["password_correct"] = False

    return False

if check_password():
    st.success("ברוך הבא למערכת!")
    st.switch_page("pages/הוספה.py")

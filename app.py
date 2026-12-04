import hmac

import streamlit as st

# st.set_page_config(layout="wide")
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

if "password_correct" not in st.session_state:
    st.session_state["password_correct"] = False


def login_page():
    st.title("מערכת ניהול הוצאות - כניסה מאובטחת")
    st.write("אנא הזן סיסמה")

    with st.form("login_form"):
        password = st.text_input("סיסמה:", type="password")
        user = st.selectbox("משתמש:", ["דניס", "ענבר"])
        submit_button = st.form_submit_button("התחבר")

    if submit_button:
        if password and hmac.compare_digest(password, st.secrets["auth_password"]):
            st.session_state["password_correct"] = True
            st.session_state["user"] = user
            st.rerun()
        else:
            st.error("❌ הסיסמה שגויה. אנא נסה/י שנית.")


def logout():
    st.session_state["password_correct"] = False
    st.session_state.pop("user", None)


if st.session_state["password_correct"]:
    # משתמש מחובר: רק עכשיו הדפים קיימים בניווט
    pages = [
        st.Page("app_pages/הוספה.py", title="הוספה", icon=":material/add_circle:", default=True),
        st.Page("app_pages/סטטוס.py", title="סטטוס", icon=":material/monitoring:"),
    ]
    with st.sidebar:
        st.caption(f"מחובר/ת: {st.session_state.get('user', '')}")
        st.button("התנתקות", icon=":material/logout:", on_click=logout)
else:
    # משתמש לא מחובר: רק דף הכניסה קיים, כל כתובת אחרת מובילה אליו
    pages = [st.Page(login_page, title="כניסה", icon=":material/lock:")]

st.navigation(pages).run()

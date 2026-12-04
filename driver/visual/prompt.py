import datetime

import streamlit as st
from model.google_sheet import GoogleSheet


def add_expense_prompt():
    categories = [
        "אופנה והנעלה מבוגרים",
        "אופנה והנעלה בנות",
        "טיפוח ויופי",
        "מסעדות ובתי קפה",
        "פנאי ואטרקציות לבנות",
        "הוצאות אישיות - ענבר",
        "הוצאות אישיות - דניס",
    ]

    left_column,mid_column, category_column = st.columns(3)

    with left_column:
        amount = st.number_input("סכום", min_value=0.0, step=1.0)
    with mid_column:
        title = st.text_input("פרטי ההוצאה", key="expense_title")
    with category_column:
        category = st.selectbox("קטגוריה", categories)

    if st.button("הוספה"):
        st.session_state["last_expense"] = {
            "amount": amount,
            "title": title,
            "category": category,
        }
        gs = GoogleSheet()
        reply = gs.add_expense(
            who=st.session_state['user'],
            title=title,
            amount=amount,
            category=category,
            date_obj=datetime.date.today(),
        )
        st.success(reply)


def simulate_expense_prompt():
    st.write("הכנס את פרטי ההוצאה המדומה:")
    add_expense_prompt()
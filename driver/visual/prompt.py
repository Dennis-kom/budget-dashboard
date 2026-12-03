import streamlit as st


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

    left_column, category_column = st.columns(2)

    with left_column:
        amount = st.number_input("סכום", min_value=0.0, step=1.0)

    with category_column:
        category = st.selectbox("קטגוריה", categories)

    if st.button("הוספה"):
        st.session_state["last_expense"] = {
            "amount": amount,
            "category": category,
        }
        #todo: add the execution button
        st.success("ההוצאה נוספה בהצלחה")


def simulate_expense_prompt():
    st.write("הכנס את פרטי ההוצאה המדומה:")
    add_expense_prompt()
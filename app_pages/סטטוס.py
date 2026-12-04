import datetime

import altair as alt
import pandas as pd
import streamlit as st

from model.google_sheet import GoogleSheet

#st.set_page_config(layout="wide")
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


@st.cache_resource
def get_sheet() -> GoogleSheet:
    return GoogleSheet()


@st.cache_data(ttl="10m", show_spinner="טוען רשימת חודשים...")
def load_months() -> list[str]:
    return get_sheet().list_month_sheets()


@st.cache_data(ttl="2m", show_spinner="טוען סטטוס מהגיליון...")
def load_status(month: str) -> pd.DataFrame:
    return pd.DataFrame(
        get_sheet().get_status(month),
        columns=["category", "budget", "actual", "remaining", "pct", "status"],
    )


st.title("סטטוס תקציב")

months = load_months()
if not months:
    st.warning("לא נמצאו גיליונות חודשיים בקובץ expences.")
    st.stop()

today = datetime.date.today()
current_month = f"{today.month}-{today.year}"

month_col, refresh_col = st.columns([4, 1], vertical_alignment="bottom")
with month_col:
    month = st.selectbox(
        "חודש",
        months,
        index=months.index(current_month) if current_month in months else 0,
    )
with refresh_col:
    if st.button("רענון", icon=":material/refresh:", width="stretch"):
        load_status.clear()
        load_months.clear()

status_df = load_status(month)

if status_df.empty:
    st.info(f"אין נתוני קטגוריות בגיליון main עבור {month}.")
    st.stop()

total_budget = status_df["budget"].sum()
total_actual = status_df["actual"].sum()
total_remaining = status_df["remaining"].sum()
used_pct = total_actual / total_budget if total_budget else 0.0

with st.container(horizontal=True):
    st.metric("תקציב חודשי", f"₪{total_budget:,.0f}", border=True)
    st.metric("הוצאות בפועל", f"₪{total_actual:,.0f}", border=True)
    st.metric("יתרה", f"₪{total_remaining:,.0f}", border=True)
    st.metric("ניצול", f"{used_pct:.0%}", border=True)

over_budget = status_df[status_df["remaining"] < 0]
if not over_budget.empty:
    st.error(
        "חריגה בקטגוריות: " + ", ".join(over_budget["category"]),
        title="חריגה מהתקציב",
        icon=":material/warning:",
    )

with st.container(border=True):
    st.subheader(f"פירוט לפי קטגוריה – {month}")
    st.dataframe(
        status_df,
        hide_index=True,
        column_config={
            "category": st.column_config.TextColumn("קטגוריה"),
            "budget": st.column_config.NumberColumn("תקציב", format="₪%,.0f"),
            "actual": st.column_config.NumberColumn("בפועל", format="₪%,.0f"),
            "remaining": st.column_config.NumberColumn("יתרה", format="₪%,.0f"),
            "pct": st.column_config.ProgressColumn(
                "ניצול", format="percent", min_value=0.0, max_value=1.0
            ),
            "status": st.column_config.TextColumn("סטטוס"),
        },
        alt="מצב התקציב לפי קטגוריה",
    )

with st.container(border=True):
    st.subheader(f"התפלגות הוצאות לפי קטגוריה – {month}")
    spend_df = status_df[status_df["actual"] > 0][["category", "actual"]].copy()
    if spend_df.empty:
        st.info("אין הוצאות בפועל בחודש זה.")
    else:
        spend_df["share"] = spend_df["actual"] / spend_df["actual"].sum()
        pie = (
            alt.Chart(spend_df)
            .mark_arc(innerRadius=0)
            .encode(
                theta=alt.Theta("actual:Q", stack=True),
                color=alt.Color(
                    "category:N",
                    title="קטגוריה",
                    sort=alt.EncodingSortField("actual", order="descending"),
                ),
                order=alt.Order("actual:Q", sort="descending"),
                tooltip=[
                    alt.Tooltip("category:N", title="קטגוריה"),
                    alt.Tooltip("actual:Q", title="בפועל", format=",.0f"),
                    alt.Tooltip("share:Q", title="חלק", format=".1%"),
                ],
            )
        )
        st.altair_chart(pie, alt="חלקה של כל קטגוריה מסך ההוצאות בחודש")

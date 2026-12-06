import plotly.express as px
import streamlit as st

from procurement import analytics as an
from procurement.ui import date_picker, fmt_kzt, load, multi_code_picker

st.set_page_config(page_title="Compare codes · Procurement Analytics", page_icon="📊", layout="wide")
st.title("Compare ENSTRU codes")

codes = multi_code_picker()
from_date = date_picker()
if not codes:
    st.info("Choose at least one ENSTRU code in the sidebar.")
    st.stop()

df = load(codes, from_date)
if df is None:
    st.stop()

st.subheader("Planned amount by year")
yearly = an.amount_by_year(df, by_code=True)
fig = px.line(yearly, x="plnPointYear", y="amount", color="refEnstruCode", markers=True,
              labels={"plnPointYear": "Financial year", "amount": "Planned amount, ₸",
                      "refEnstruCode": "ENSTRU code"})
fig.update_xaxes(dtick=1)
st.plotly_chart(fig, width="stretch")

st.subheader("Totals by code")
totals = (df.groupby("refEnstruCode")
            .agg(items=("id", "count"), customers=("subjectBiin", "nunique"), amount=("amount", "sum"))
            .sort_values("amount", ascending=False)
            .reset_index())
totals["amount"] = totals["amount"].map(fmt_kzt)
st.dataframe(totals.rename(columns={"refEnstruCode": "ENSTRU code", "items": "Plan items",
                                    "customers": "Customers", "amount": "Planned amount"}),
             width="stretch", hide_index=True)

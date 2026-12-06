import plotly.express as px
import streamlit as st

from procurement import analytics as an
from procurement.ui import date_picker, fmt_kzt, load, single_code_picker

st.set_page_config(page_title="Single code · Procurement Analytics", page_icon="📊", layout="wide")
st.title("Analytics for one ENSTRU code")

code = single_code_picker()
from_date = date_picker()
if not code:
    st.stop()

df = load([code], from_date)
if df is None:
    st.stop()

st.caption(f"ENSTRU **{code}** · plan items changed since **{from_date}**")

# Key figures
s = an.summary(df)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Plan items", f"{s['items']:,}")
c2.metric("Customers", f"{s['customers']:,}")
c3.metric("Total planned amount", fmt_kzt(s["total_amount"]))
c4.metric("Median item amount", fmt_kzt(s["median_amount"]))

# Customers
left, right = st.columns(2)
with left:
    st.subheader("Top customers by number of plan items")
    top = an.top_customers_by_items(df)
    fig = px.bar(top, x="items", y="customer", orientation="h",
                 labels={"items": "Plan items", "customer": ""})
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Top customers by planned amount")
    top = an.top_customers_by_amount(df)
    fig = px.bar(top, x="amount", y="customer", orientation="h",
                 labels={"amount": "Planned amount, ₸", "customer": ""})
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, width="stretch")

# Amounts
left, right = st.columns(2)
with left:
    st.subheader("Planned amount by year")
    yearly = an.amount_by_year(df)
    fig = px.line(yearly, x="plnPointYear", y="amount", markers=True,
                  labels={"plnPointYear": "Financial year", "amount": "Planned amount, ₸"})
    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Distribution of item amounts")
    fig = px.histogram(df[df["amount"] > 0], x="amount", nbins=50, log_x=True,
                       labels={"amount": "Planned amount per item, ₸ (log scale)"})
    fig.update_layout(yaxis_title="Plan items")
    st.plotly_chart(fig, width="stretch")

# Methods and seasonality
left, right = st.columns(2)
with left:
    st.subheader("Procurement methods")
    fig = px.pie(an.methods_share(df), values="items", names="method", hole=0.4,
                 labels={"method": "Method ID", "items": "Plan items"})
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Planned procurement month")
    fig = px.bar(an.items_by_month(df), x="month", y="items",
                 labels={"month": "", "items": "Plan items"})
    st.plotly_chart(fig, width="stretch")

st.subheader("Item amount by procurement method")
fig = px.box(df.assign(method=df["refTradeMethodsId"].astype("Int64").astype(str)),
             x="method", y="amount", log_y=True,
             labels={"method": "Method ID", "amount": "Planned amount, ₸ (log scale)"})
st.plotly_chart(fig, width="stretch")

with st.expander("Raw data"):
    st.dataframe(df, width="stretch", hide_index=True)
    st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8"),
                       file_name=f"plans_{code}_{from_date}.csv", mime="text/csv")

import streamlit as st

st.set_page_config(page_title="Kazakhstan Public Procurement Analytics", page_icon="📊", layout="wide")

st.title("📊 Kazakhstan Public Procurement Analytics")
st.markdown(
    """
Interactive analytics of **public procurement plans** in Kazakhstan, built on the open
[goszakup.gov.kz](https://goszakup.gov.kz) GraphQL API.

Built for the **IEEE Machine Learning Hackathon — KPMG Challenge (Feb 2025)**, where it took **1st place among 23 teams**.

Plan items are grouped by **ENSTRU code** (the national classifier of goods, works and services).
Pick a page in the sidebar:

- **Single code**: key figures, top customers, spending by year, procurement methods and seasonality for one code.
- **Compare codes**: planned spending over time for several codes side by side.
"""
)

st.caption("Data: Unified Public Procurement Portal of the Republic of Kazakhstan (goszakup.gov.kz).")

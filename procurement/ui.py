"""Streamlit widgets shared by the pages."""

import datetime

import pandas as pd
import streamlit as st

from .api import ApiError, fetch_many
from .config import DEFAULT_CODE, ENSTRU_CODES


def date_picker() -> str:
    default = datetime.date(datetime.date.today().year - 1, 1, 1)
    value = st.sidebar.date_input("Plan items changed since", default, max_value=datetime.date.today())
    return value.isoformat()


def single_code_picker() -> str:
    options = ENSTRU_CODES + ["Other…"]
    choice = st.sidebar.selectbox("ENSTRU code", options, index=options.index(DEFAULT_CODE))
    if choice == "Other…":
        choice = st.sidebar.text_input("Enter an ENSTRU code", placeholder="702213.000.000001").strip()
    return choice


def multi_code_picker() -> list[str]:
    return st.sidebar.multiselect("ENSTRU codes", ENSTRU_CODES, default=[DEFAULT_CODE])


def load(codes: list[str], from_date: str) -> pd.DataFrame | None:
    """Fetch data with a spinner; show the error and return None if the API call fails."""
    try:
        with st.spinner("Loading procurement plans from goszakup.gov.kz…"):
            df = fetch_many(codes, from_date)
    except ApiError as exc:
        st.error(str(exc))
        return None
    if df.empty:
        st.info("No plan items found. Try another code or an earlier date.")
        return None
    return df


def fmt_kzt(value: float) -> str:
    for unit, size in (("bn", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(value) >= size:
            return f"{value / size:,.1f} {unit} ₸"
    return f"{value:,.0f} ₸"

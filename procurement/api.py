"""Client for the goszakup.gov.kz GraphQL API (procurement plans)."""

import pandas as pd
import requests
import streamlit as st

from .config import API_URL, PAGE_SIZE, get_token

PLAN_FIELDS = [
    "id",
    "subjectBiin",          # customer BIN
    "subjectNameRu",        # customer name
    "nameRu",               # item name
    "refTradeMethodsId",    # planned procurement method
    "count",
    "price",                # price per unit
    "amount",               # total approved amount
    "refMonthsId",          # planned procurement month
    "plnPointYear",         # financial year
    "refEnstruCode",
    "timestamp",            # last modification date
]

NUMERIC_FIELDS = ["count", "price", "amount", "refMonthsId", "plnPointYear", "refTradeMethodsId"]

QUERY = """
query getPlans($enstru: String!, $timestamp: [String], $limit: Int, $after: Int) {
  Plans(filter: { refEnstruCode: $enstru, timestamp: $timestamp }, limit: $limit, after: $after) {
    %s
  }
}
""" % "\n    ".join(PLAN_FIELDS)


class ApiError(RuntimeError):
    pass


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_plans(enstru_code: str, from_date: str) -> pd.DataFrame:
    """Download every plan item for one ENSTRU code changed since `from_date` (YYYY-MM-DD)."""
    token = get_token()
    if not token:
        raise ApiError("No API token. Set GOSZAKUP_TOKEN in .streamlit/secrets.toml or the environment.")

    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    rows, after = [], 0
    while True:
        variables = {"enstru": enstru_code, "timestamp": [from_date], "limit": PAGE_SIZE, "after": after}
        try:
            response = requests.post(API_URL, json={"query": QUERY, "variables": variables},
                                     headers=headers, timeout=30)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ApiError(f"Request to goszakup.gov.kz failed: {exc}") from exc

        payload = response.json()
        if payload.get("errors"):
            raise ApiError(f"API returned errors: {payload['errors']}")

        page = (payload.get("data") or {}).get("Plans") or []
        rows.extend(page)
        if len(page) < PAGE_SIZE:
            break
        after = page[-1]["id"]

    return to_frame(rows)


def to_frame(rows: list[dict]) -> pd.DataFrame:
    """Build a DataFrame with the expected columns and numeric types, even when `rows` is empty."""
    df = pd.DataFrame(rows, columns=PLAN_FIELDS)
    for col in NUMERIC_FIELDS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def fetch_many(codes: list[str], from_date: str) -> pd.DataFrame:
    frames = [fetch_plans(code, from_date) for code in codes]
    return pd.concat(frames, ignore_index=True) if frames else to_frame([])

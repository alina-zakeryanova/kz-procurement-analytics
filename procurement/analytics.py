"""Pure pandas aggregations used by the dashboard (no Streamlit here, so they are easy to test)."""

import pandas as pd

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def summary(df: pd.DataFrame) -> dict:
    return {
        "items": len(df),
        "customers": df["subjectBiin"].nunique(),
        "total_amount": float(df["amount"].sum()),
        "median_amount": float(df["amount"].median()) if len(df) else 0.0,
    }


def _customers(df: pd.DataFrame) -> pd.DataFrame:
    """Group by BIN (names are not unique) and keep the most common name for each BIN."""
    return df.groupby("subjectBiin").agg(
        customer=("subjectNameRu", lambda s: s.mode().iat[0] if not s.mode().empty else ""),
        items=("id", "count"),
        amount=("amount", "sum"),
    )


def top_customers_by_items(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return _customers(df).nlargest(n, "items").reset_index()


def top_customers_by_amount(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return _customers(df).nlargest(n, "amount").reset_index()


def amount_by_year(df: pd.DataFrame, by_code: bool = False) -> pd.DataFrame:
    keys = ["plnPointYear", "refEnstruCode"] if by_code else ["plnPointYear"]
    return df.groupby(keys, as_index=False)["amount"].sum().sort_values("plnPointYear")


def methods_share(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    counts = df["refTradeMethodsId"].astype("Int64").astype(str).value_counts()
    top = counts.head(n)
    other = counts.iloc[n:].sum()
    if other:
        top = pd.concat([top, pd.Series({"Other": other})])
    return top.rename_axis("method").reset_index(name="items")


def items_by_month(df: pd.DataFrame) -> pd.DataFrame:
    counts = df["refMonthsId"].value_counts().reindex(range(1, 13), fill_value=0)
    return pd.DataFrame({"month": MONTHS, "items": counts.to_numpy()})

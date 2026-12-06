from procurement import analytics as an
from procurement.api import to_frame


def sample():
    rows = [
        {"id": 1, "subjectBiin": "A", "subjectNameRu": "Org A", "amount": "100", "plnPointYear": 2024,
         "refTradeMethodsId": 3, "refMonthsId": 1, "refEnstruCode": "x"},
        {"id": 2, "subjectBiin": "A", "subjectNameRu": "Org A", "amount": "50", "plnPointYear": 2025,
         "refTradeMethodsId": 3, "refMonthsId": 1, "refEnstruCode": "x"},
        {"id": 3, "subjectBiin": "B", "subjectNameRu": "Org B", "amount": "1000", "plnPointYear": 2025,
         "refTradeMethodsId": 2, "refMonthsId": 12, "refEnstruCode": "y"},
    ]
    return to_frame(rows)


def test_to_frame_types_and_empty():
    df = sample()
    assert df["amount"].dtype.kind in "if"
    assert list(to_frame([]).columns) == list(df.columns)


def test_summary():
    s = an.summary(sample())
    assert s == {"items": 3, "customers": 2, "total_amount": 1150.0, "median_amount": 100.0}


def test_top_customers_are_largest_first():
    df = sample()
    assert an.top_customers_by_items(df)["customer"].tolist() == ["Org A", "Org B"]
    assert an.top_customers_by_amount(df)["customer"].tolist() == ["Org B", "Org A"]


def test_amount_by_year():
    by_year = an.amount_by_year(sample())
    assert by_year["amount"].tolist() == [100.0, 1050.0]
    assert len(an.amount_by_year(sample(), by_code=True)) == 3


def test_months_cover_whole_year():
    months = an.items_by_month(sample())
    assert len(months) == 12
    assert months["items"].tolist()[0] == 2 and months["items"].tolist()[-1] == 1


def test_methods_share_groups_tail():
    share = an.methods_share(sample(), n=1)
    assert share["method"].tolist() == ["3", "Other"]
    assert share["items"].tolist() == [2, 1]

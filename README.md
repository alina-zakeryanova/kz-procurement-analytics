# Kazakhstan Public Procurement Analytics

🏆 **1st place of 23 teams, IEEE Machine Learning Hackathon: KPMG Challenge (February 2025)**

This is an interactive Streamlit dashboard for analyzing Kazakhstan's public procurement plans. It pulls live data
from the open [goszakup.gov.kz](https://goszakup.gov.kz) GraphQL API, then shows who buys which services, how much is planned and
when, and which procurement methods are used. The data can be filtered by ENSTRU code, the national classifier
of goods, works, and services.

<!-- TODO: add a screenshot or GIF of the dashboard, e.g. docs/screenshot.png -->
<!-- TODO: add the live demo link after deploying to Streamlit Community Cloud -->

## The problem

Auditors and analysts at KPMG wanted a quick way to explore the public procurement market for a given category
of services, such as consulting or audit. They needed to see the size of the market, its main customers, how
spending changes from year to year, and how purchases are made. They wanted all of this without downloading
and cleaning exports by hand.

## Features

**Single code**, for one ENSTRU code:
- Key figures: number of plan items, number of customers, total planned amount, and median amount per item.
- Top 10 customers by number of plan items and by planned amount. Customers are grouped by BIN, because names are not unique.
- Planned amount by financial year.
- Distribution of item amounts on a log scale.
- Share of each procurement method, with item amounts per method.
- Seasonality: the month in which each purchase is planned.
- The raw data as a table, with a CSV export.

**Compare codes:** planned spending over time and totals for several ENSTRU codes side by side.

## How it works

```
goszakup.gov.kz GraphQL API ──► procurement/api.py ──► procurement/analytics.py ──► Streamlit pages
  (Plans, paginated)            (fetching, caching,    (pandas aggregations,
                                 type conversion)       covered by unit tests)
```

- Requests are paginated and cached for an hour with `st.cache_data`.
- The API token is read from Streamlit secrets or an environment variable and is never stored in the code.
- The aggregations are plain pandas functions, so they can be tested without Streamlit.

## Project structure

```
app.py                     # landing page
pages/
  1_Single_code.py         # analytics for one ENSTRU code
  2_Compare_codes.py       # comparison across codes
procurement/
  api.py                   # GraphQL client
  analytics.py             # aggregations
  config.py                # settings, ENSTRU code list, token lookup
  ui.py                    # shared widgets and formatting
tests/test_analytics.py
```

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# put your goszakup.gov.kz API token into .streamlit/secrets.toml

streamlit run app.py
```

Run the tests with:

```bash
pip install -r requirements-dev.txt
pytest
```

## Tech stack

Python · Streamlit · pandas · Plotly · GraphQL (requests) · pytest

## Roadmap

- Show the winning suppliers using contract data (`Contract` and `Lots`). Right now the dashboard covers procurement plans only.
- Flag unusual planned prices per unit within an ENSTRU code, using robust z-scores or Isolation Forest.
- Show readable names for procurement methods instead of their numeric IDs.

## Hackathon submission

The code as it was submitted at the hackathon is tagged
[`kpmg-hackathon-submission`](../../tree/kpmg-hackathon-submission). The code in `main` is a cleaned-up
version made after the event.

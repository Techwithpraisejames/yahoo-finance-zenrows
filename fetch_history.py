from urllib.parse import quote

import pandas as pd

from fetch_quote import zenrows_get, DEFAULT_TICKER


def fetch_history(ticker):
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/"
        f"{quote(ticker, safe='')}?range=1mo&interval=1d"
    )
    response = zenrows_get(url)
    chart = response.json()["chart"]

    if chart.get("error"):
        raise ValueError(f"Chart API: {chart['error']}")

    results = chart.get("result") or []
    if not results or not results[0].get("timestamp"):
        raise ValueError(f"No price history returned for {ticker}.")

    result = results[0]
    dates = pd.to_datetime(result["timestamp"], unit="s", utc=True)
    timezone = result["meta"]["exchangeTimezoneName"]

    # use the exchange's local trading dates
    dates = dates.tz_convert(timezone).date
    prices = result["indicators"]["quote"][0]
    columns = ["open", "high", "low", "close", "volume"]
    history = pd.DataFrame(prices, index=dates, columns=columns)
    history.index.name = "date"
    history = history.dropna(subset=["close"]).sort_index()

    if history.empty:
        raise ValueError(f"No closing prices returned for {ticker}.")

    return history


if __name__ == "__main__":
    history = fetch_history(DEFAULT_TICKER)
    print(history.head().to_string())

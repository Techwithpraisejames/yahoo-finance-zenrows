import json
import os
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://api.zenrows.com/v1/"
DEFAULT_TICKER = "AAPL"


def zenrows_get(url, **options):
    params = {
        "apikey": os.environ["ZENROWS_API_KEY"],
        "url": url,
        "mode": "auto",
        **options,
    }

    try:
        response = requests.get(
            API_URL, params=params, timeout=180, allow_redirects=False
        )
    except requests.RequestException:
        raise RuntimeError("Unable to complete the HTTP request.") from None

    if response.status_code != 200:
        try:
            code = response.json().get("code", "unknown")
        except (ValueError, AttributeError):
            code = "unknown"

        raise RuntimeError(f"HTTP {response.status_code} ({code}).")

    return response


def parse_quote(payload):
    parsed = payload.get("parsed")
    if not isinstance(parsed, dict) or not parsed:
        raise ValueError("No structured quote data returned.")

    soup = BeautifulSoup(payload["html"], "html.parser")

    def read_value(field):
        # select the visible value outside the shadow template
        selector = f'[data-testid="{field}"] number-flow-svelte > span'
        element = soup.select_one(selector)
        if element is None:
            raise ValueError(f"Missing quote field: {field}")
        return element.get_text(strip=True)

    security = parsed.get("security") or {}
    stats = parsed.get("key_statistics") or {}
    price = parsed.get("price") or {}

    return {
        "ticker": security.get("ticker"),
        "currency": security.get("currency"),
        "current_price": float(read_value("qsp-price").replace(",", "")),
        "price_change": float(read_value("qsp-price-change").replace(",", "")),
        "price_change_percent": read_value("qsp-price-change-percent").strip("()"),
        "market_cap": stats.get("market_cap"),
        "pe_ratio_ttm": stats.get("pe_ratio_ttm"),
        "market_time_notice": price.get("market_time_notice"),
    }


def fetch_quote(ticker):
    url = f"https://finance.yahoo.com/quote/{quote(ticker, safe='')}/"
    response = zenrows_get(url, extract="auto")
    return parse_quote(response.json())


if __name__ == "__main__":
    result = fetch_quote(DEFAULT_TICKER)
    print(json.dumps(result, indent=2, ensure_ascii=False))

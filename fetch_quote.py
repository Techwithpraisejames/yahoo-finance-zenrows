import json
import os
from urllib.parse import quote

import requests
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


def fetch_quote(ticker):
    url = f"https://finance.yahoo.com/quote/{quote(ticker, safe='')}/"
    response = zenrows_get(url, extract="auto")
    parsed = response.json().get("parsed")

    if not isinstance(parsed, dict) or not parsed:
        raise ValueError("No structured quote data returned.")

    return parsed


if __name__ == "__main__":
    result = fetch_quote(DEFAULT_TICKER)
    print(json.dumps(result, indent=2, ensure_ascii=False))

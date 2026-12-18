import json
import math
import os
import time
from pathlib import Path
from urllib.parse import quote

import requests

from fetch_quote import parse_quote

BATCH_URL = "https://async.api.zenrows.com/v1/jobs"
WATCHLIST = ["AAPL", "MSFT", "GOOG"]
CACHE_FILE = Path("quote_cache.json")
CACHE_TTL = 300


def batch_quotes(tickers):
    headers = {"X-API-Key": os.environ["ZENROWS_API_KEY"]}
    payload = {
        "type": "regular",
        "status": "closed",
        "zenrows_params": {"mode": "auto", "extract": "auto"},
        "tasks": [
            {
                "url": f"https://finance.yahoo.com/quote/{quote(ticker, safe='')}/",
                "external_id": ticker,
            }
            for ticker in tickers
        ],
    }
    response = requests.post(BATCH_URL, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    job_id = response.json()["job_id"]
    job_url = f"{BATCH_URL}/{job_id}"
    print(f"Submitted job: {job_id}")

    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        response = requests.get(job_url, headers=headers, timeout=30)
        response.raise_for_status()
        run = response.json()["latest_run"]
        if run["status"] == "completed":
            break
        if run["status"] in {"stopped", "failed"}:
            raise RuntimeError(f"Batch run ended with status: {run['status']}")
        time.sleep(5)
    else:
        raise TimeoutError("Batch job is still running. Check the job ID above.")

    response = requests.get(
        f"{job_url}/results", headers=headers,
        params={"status": "successful"}, timeout=30,
    )
    response.raise_for_status()

    quotes = {}
    for row in response.json()["results"]:
        ticker = row["external_id"]
        if ticker not in tickers or not row.get("result_url"):
            continue
        try:
            # download the result using its signed URL
            result = requests.get(row["result_url"], timeout=60)
            result.raise_for_status()
            data = parse_quote(result.json())
            price = data["current_price"]
            if data["ticker"] != ticker or not math.isfinite(price) or price <= 0:
                raise ValueError("Invalid quote")
        except (requests.RequestException, ValueError, KeyError, TypeError):
            print(f"{ticker}: quote unavailable")
            continue
        quotes[ticker] = data
    return quotes


def main():
    cache = json.loads(CACHE_FILE.read_text()) if CACHE_FILE.exists() else {}
    now = time.time()
    quotes = {
        ticker: cache[ticker]["quote"]
        for ticker in WATCHLIST
        if ticker in cache and 0 <= now - cache[ticker]["fetched_at"] < CACHE_TTL
    }
    pending = [ticker for ticker in WATCHLIST if ticker not in quotes]
    print(f"Cache hits: {len(quotes)}/{len(WATCHLIST)}")

    for attempt in range(2):
        if not pending:
            break
        if attempt:
            print(f"Retrying: {', '.join(pending)}")
            time.sleep(5)
        fresh = batch_quotes(pending)
        for ticker, data in fresh.items():
            cache[ticker] = {"fetched_at": time.time(), "quote": data}
            quotes[ticker] = data
        CACHE_FILE.write_text(json.dumps(cache, indent=2))
        pending = [ticker for ticker in pending if ticker not in fresh]

    for ticker in pending:
        print(f"{ticker}: no valid quote retrieved")

    print(json.dumps([quotes[t] for t in WATCHLIST if t in quotes], indent=2))


if __name__ == "__main__":
    main()

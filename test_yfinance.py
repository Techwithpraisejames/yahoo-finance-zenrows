import argparse
import io
import logging
import time
from datetime import datetime, timezone

import pandas as pd
import requests
import yfinance as yf
from yfinance.exceptions import YFRateLimitError

SYMBOL_URL = "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt"
CHECKPOINTS = (50, 500, 1000)


def get_tickers(limit):
    response = requests.get(SYMBOL_URL, timeout=30)
    response.raise_for_status()
    directory = pd.read_csv(io.StringIO(response.text), sep="|")
    stocks = directory[
        (directory["Test Issue"] == "N")
        & (directory["ETF"] == "N")
        & directory["Security Name"].str.contains(
            "common stock", case=False, na=False
        )
        & directory["Symbol"].str.fullmatch(r"[A-Z]{1,5}", na=False)
    ]
    tickers = sorted(stocks["Symbol"].unique())
    if len(tickers) < limit:
        raise ValueError("The symbol directory has too few eligible tickers.")
    return tickers[:limit]


class RateLimitMonitor(logging.Handler):
    def __init__(self):
        super().__init__()
        self.detected = False

    def emit(self, record):
        message = record.getMessage().lower()
        if "429" in message or "rate-limit" in message or "too many requests" in message:
            self.detected = True


def main(limit):
    print(f"Test started (UTC): {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
    print(f"yfinance version: {yf.__version__}")
    print(f"Target: {limit} distinct tickers")
    yf.config.debug.hide_exceptions = False
    yf.config.network.retries = 0
    monitor = RateLimitMonitor()
    logger = logging.getLogger("yfinance")
    logger.setLevel(logging.WARNING)
    logger.addHandler(monitor)

    successful = empty = errors = consecutive_errors = 0
    for attempted, ticker in enumerate(get_tickers(limit), start=1):
        try:
            history = yf.Ticker(ticker).history(
                period="1mo", auto_adjust=False, actions=False, timeout=10
            )
            if history.empty or history["Close"].dropna().empty:
                empty += 1
                consecutive_errors += 1
                print(f"{ticker}: empty history", flush=True)
            else:
                successful += 1
                consecutive_errors = 0
        except YFRateLimitError as error:
            errors += 1
            monitor.detected = True
            print(f"{ticker}: {error}", flush=True)
        except Exception as error:
            errors += 1
            consecutive_errors += 1
            print(f"{ticker}: {type(error).__name__}: {error}", flush=True)

        if attempted in CHECKPOINTS or attempted % 50 == 0 or monitor.detected:
            print(
                f"Attempted: {attempted} | Valid: {successful} | "
                f"Empty: {empty} | Errors: {errors}", flush=True
            )
        # stop sending requests when a rate-limit signal appears
        if monitor.detected:
            print(f"Rate-limit signal at ticker {attempted} ({ticker}). Stopping.")
            break
        if consecutive_errors >= 5:
            print("Five consecutive unsuccessful ticker calls. Stopping.")
            break
        if attempted < limit:
            time.sleep(1)
    else:
        print("Completed without an observed rate-limit signal.")

    print(
        f"Final: {attempted} attempted, {successful} valid, "
        f"{empty} empty, {errors} errors."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, choices=CHECKPOINTS, default=50)
    main(parser.parse_args().limit)

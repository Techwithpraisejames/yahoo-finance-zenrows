import matplotlib.pyplot as plt
import pandas as pd

from fetch_history import fetch_history, DEFAULT_TICKER


def main():
    history = fetch_history(DEFAULT_TICKER)
    history.index = pd.to_datetime(history.index)

    # calculate the average over the last five trading sessions
    history["sma_5"] = history["close"].rolling(window=5).mean()
    print(history[["close", "sma_5"]].tail().round(2).to_string())

    ax = history[["close", "sma_5"]].rename(
        columns={"close": "Closing price", "sma_5": "5-day moving average"}
    ).plot(figsize=(10, 5), title=f"{DEFAULT_TICKER} closing price and moving average")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (USD)")
    ax.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig("price_chart.png", dpi=150)
    plt.close()
    print("Chart saved to price_chart.png")


if __name__ == "__main__":
    main()

# Yahoo Finance API: How to Get Stock Data Without Getting Blocked

Python examples for retrieving public Yahoo Finance stock quotes and historical prices with Zenrows Fetch, Extract, and Batch.

## Setup

Requires Python 3.10 or later and a [Zenrows API key](https://app.zenrows.com/register).

```bash
git clone https://github.com/Techwithpraisejames/yahoo-finance-zenrows.git
cd yahoo-finance-zenrows
python -m venv .venv
```

Activate the virtual environment.

macOS and Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and enter your Zenrows API key.

## Examples

| Script | Description |
| --- | --- |
| `yfinance_quickstart.py` | Fetches a quote and one month of historical data directly with yfinance. |
| `test_yfinance.py` | Tests progressively larger lists of Nasdaq-listed tickers and reports observed errors. |
| `fetch_quote.py` | Retrieves structured data from the Yahoo Finance AAPL quote page. |
| `fetch_history.py` | Retrieves one month of daily open, high, low, close, and volume data as a pandas DataFrame. |
| `batch_quotes.py` | Retrieves quotes for a watchlist and caches them for five minutes. |
| `analyze_prices.py` | Calculates a five-day moving average and saves a price chart. |

Run the examples:

```bash
python yfinance_quickstart.py
python fetch_quote.py
python fetch_history.py
python batch_quotes.py
python analyze_prices.py
```

For the rate-limit experiment, run `python test_yfinance.py --limit 50`. The optional limits of 500 and 1,000 tickers are for the extended test. Requests are paced sequentially and the test stops on a rate-limit signal. The yfinance examples do not require a Zenrows API key.

The analysis example saves its chart as `price_chart.png`.

The chart endpoint is unofficial and undocumented. These examples are for educational and personal research use.

## License

[MIT](LICENSE)

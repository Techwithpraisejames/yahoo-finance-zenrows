import yfinance as yf

stock = yf.Ticker("AAPL")
print(stock.fast_info["last_price"])
print(stock.history(period="1mo", auto_adjust=False, actions=False).head())

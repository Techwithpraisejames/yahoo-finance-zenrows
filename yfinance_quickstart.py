import yfinance as yf

stock = yf.Ticker("AAPL")
print(f"Price: {stock.info['regularMarketPrice']:.2f}")
print(stock.history(period="1mo", auto_adjust=False, actions=False).head())

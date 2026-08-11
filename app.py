import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

# Page configuration
st.set_page_config(
    page_title="Small-Cap Green Light Screener", layout="wide"
)

st.title("🟢 Small-Cap 'Green Light' Stock Screener")
st.markdown(
    "Scanning target small-cap stocks priced between **$3 and $18** with positive momentum indicators (RSI & Moving Averages)."
)

# Sidebar controls for filtering
st.sidebar.header("Screener Parameters")
min_price = st.sidebar.number_input("Min Price ($)", value=3.0, step=1.0)
max_price = st.sidebar.number_input("Max Price ($)", value=18.0, step=1.0)

# Sample list of popular small-cap / volatile tickers to scan
# (You can expand this list anytime)
default_tickers = [
    "SOUN",
    "PLUG",
    "CLSK",
    "HIVE",
    "BITF",
    "LAZR",
    "LUMN",
    "OPEN",
    "BB",
    "NIO",
    "SIRI",
    "IRBT",
    "FSRV",
    "GOGO",
    "WISA",
    "MARA",
    "RIOT",
]

selected_tickers = st.sidebar.text_area(
    "Tickers to Scan (comma-separated)", value=", ".join(default_tickers)
)


# Function to calculate Relative Strength Index (RSI)
def calculate_rsi(data, window=14):
  delta = data["Close"].diff()
  gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
  loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
  rs = gain / loss
  rsi = 100 - (100 / (1 + rs))
  return rsi


if st.button("Run Green Light Scan"):
  tickers_list = [t.strip().upper() for t in selected_tickers.split(",")]

  with st.spinner(
      "Fetching live market data and calculating technical indicators..."
  ):
    scan_results = []

    for ticker in tickers_list:
      try:
        stock = yf.Ticker(ticker)
        # Fetch last 3 months of daily data for technicals
        hist = stock.history(period="3mo")

        if hist.empty or len(hist) < 50:
          continue

        current_price = hist["Close"].iloc[-1]

        # Check Price Bounds First to save processing
        if not (min_price <= current_price <= max_price):
          continue

        # Calculate 50-day Exponential Moving Average
        hist["EMA_50"] = hist["Close"].ewm(span=50, adjust=False).mean()
        current_ema50 = hist["EMA_50"].iloc[-1]

        # Calculate RSI
        hist["RSI"] = calculate_rsi(hist)
        current_rsi = hist["RSI"].iloc[-1]

        # Get Market Cap safely from info dictionary
        info = stock.info
        market_cap = info.get("marketCap", 0)

        # Apply "Green Light" Logic Criteria:
        # 1. Price is above 50-day EMA (Medium-term uptrend)
        # 2. RSI is healthy (e.g., between 40 and 65, not massively overbought yet)
        if current_price > current_ema50 and 40 <= current_rsi <= 65:
          scan_results.append({
              "Ticker": ticker,
              "Price ($)": round(current_price, 2),
              "50 EMA ($)": round(current_ema50, 2),
              "RSI": round(current_rsi, 1),
              "Market Cap ($M)": (
                  round(market_cap / 1e6, 1) if market_cap else "N/A"
              ),
              "Status": "🟢 GREEN LIGHT",
          })

      except Exception as e:
        continue

    # Display Results in Streamlit Table
    if scan_results:
      result_df = pd.DataFrame(scan_results)
      st.success(f"Found {len(result_df)} matching 'Green Light' setups!")
      st.dataframe(result_df, use_container_width=True)
    else:
      st.warning(
        "No stocks currently match all strict Green Light criteria from your"
        " list. Try adjusting your parameters or expanding the ticker pool."
      )

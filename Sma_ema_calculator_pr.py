import streamlit as st
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="Indian Stock SMA EMA Signal",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Indian Stock SMA & EMA BUY/SELL System")

st.write(
    "Analyze Indian stocks using SMA and EMA crossover strategy."
)

# ---------------------------------------------------
# STOCK LIST
# ---------------------------------------------------

stocks = {
    "Reliance": "RELIANCE.NS",
    "TCS": "TCS.NS",
    "Infosys": "INFY.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "SBI": "SBIN.NS",
    "Wipro": "WIPRO.NS",
    "ITC": "ITC.NS",
    "Adani Enterprises": "ADANIENT.NS",
    "Bharti Airtel": "BHARTIARTL.NS"
}

# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------

st.sidebar.header("Settings")

selected_stock = st.sidebar.selectbox(
    "Select Stock",
    list(stocks.keys())
)

short_window = st.sidebar.slider(
    "Short Moving Average",
    5,
    50,
    20
)

long_window = st.sidebar.slider(
    "Long Moving Average",
    20,
    200,
    50
)

moving_type = st.sidebar.radio(
    "Select Indicator",
    ["SMA", "EMA"]
)

# ---------------------------------------------------
# FETCH DATA
# ---------------------------------------------------

ticker = stocks[selected_stock]

df = yf.download(
    ticker,
    period="1y"
)

df.reset_index(inplace=True)

# ---------------------------------------------------
# CALCULATE SMA / EMA
# ---------------------------------------------------

if moving_type == "SMA":

    df["Short_MA"] = (
        df["Close"]
        .rolling(window=short_window)
        .mean()
    )

    df["Long_MA"] = (
        df["Close"]
        .rolling(window=long_window)
        .mean()
    )

else:

    df["Short_MA"] = (
        df["Close"]
        .ewm(span=short_window, adjust=False)
        .mean()
    )

    df["Long_MA"] = (
        df["Close"]
        .ewm(span=long_window, adjust=False)
        .mean()
    )

# ---------------------------------------------------
# GENERATE SIGNALS
# ---------------------------------------------------

df["Signal"] = 0

df.loc[
    df["Short_MA"] > df["Long_MA"],
    "Signal"
] = 1

df.loc[
    df["Short_MA"] < df["Long_MA"],
    "Signal"
] = -1

latest_signal = df["Signal"].iloc[-1]

# ---------------------------------------------------
# BUY / SELL OUTPUT
# ---------------------------------------------------

st.subheader("Trading Signal")

if latest_signal == 1:
    st.success("✅ BUY Signal Generated")

elif latest_signal == -1:
    st.error("❌ SELL Signal Generated")

else:
    st.warning("⚠ HOLD")

# ---------------------------------------------------
# SHOW DATA
# ---------------------------------------------------

st.subheader("Stock Data")

st.dataframe(df.tail())

# ---------------------------------------------------
# PLOT
# ---------------------------------------------------

st.subheader("Price Chart")

fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(
    df["Date"],
    df["Close"],
    label="Closing Price"
)

ax.plot(
    df["Date"],
    df["Short_MA"],
    label=f"Short {moving_type}"
)

ax.plot(
    df["Date"],
    df["Long_MA"],
    label=f"Long {moving_type}"
)

ax.set_title(f"{selected_stock} Stock Analysis")
ax.set_xlabel("Date")
ax.set_ylabel("Price")
ax.legend()

st.pyplot(fig)

# ---------------------------------------------------
# LATEST VALUES
# ---------------------------------------------------

st.subheader("Latest Indicator Values")

col1, col2 = st.columns(2)

col1.metric(
    "Short Moving Average",
    round(df["Short_MA"].iloc[-1], 2)
)

col2.metric(
    "Long Moving Average",
    round(df["Long_MA"].iloc[-1], 2)
)

# ---------------------------------------------------
# FOOTER
# ---------------------------------------------------

st.info(
    "BUY = Short MA crosses above Long MA\n"
    "SELL = Short MA crosses below Long MA"
)

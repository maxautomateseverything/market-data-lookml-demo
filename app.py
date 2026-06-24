import duckdb
import streamlit as st

DB_PATH = "data/market_data.duckdb"

st.set_page_config(page_title="Market Analytics Demo", layout="wide")
st.title("Market Data Analytics Demo")
st.caption("Python + yfinance + DuckDB + SQL marts + LookML-style semantic layer")

con = duckdb.connect(DB_PATH, read_only=True)

tickers = con.execute(
    """
    SELECT DISTINCT ticker
    FROM mart_daily_stock_metrics
    ORDER BY ticker
    """
).fetchdf()["ticker"].tolist()

selected_ticker = st.selectbox("Select ticker", tickers)

df = con.execute(
    """
    SELECT
        trading_date,
        ticker,
        close,
        daily_return,
        cumulative_return,
        rolling_30d_volatility,
        drawdown,
        volume
    FROM mart_daily_stock_metrics
    WHERE ticker = ?
    ORDER BY trading_date
    """,
    [selected_ticker],
).fetchdf()

summary = con.execute(
    """
    SELECT *
    FROM mart_ticker_summary
    WHERE ticker = ?
    """,
    [selected_ticker],
).fetchdf()

if not summary.empty:
    row = summary.iloc[0]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Latest close", f"{row['latest_close']:.2f}")
    col2.metric("Cumulative return", f"{row['latest_cumulative_return']:.2%}")
    col3.metric("Max drawdown", f"{row['max_drawdown']:.2%}")
    col4.metric("Trading days", f"{int(row['trading_days']):,}")

st.subheader("Close price")
st.line_chart(df.set_index("trading_date")["close"])

st.subheader("Cumulative return")
st.line_chart(df.set_index("trading_date")["cumulative_return"])

st.subheader("Rolling 30-day volatility")
st.line_chart(df.set_index("trading_date")["rolling_30d_volatility"])

st.subheader("Latest rows")
st.dataframe(df.tail(25), use_container_width=True)

con.close()

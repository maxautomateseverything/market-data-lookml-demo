from datetime import datetime, timezone
import time
import random
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

from src import config
from src.config import (
    RAW_DATA_DIR,
    RAW_PRICES_FILE,
    TICKERS,
    START_DATE,
    END_DATE,
    METADATA_FILE,
)
from src.database import create_tables, insert_raw_prices, insert_metadata


def _get_config_value(name: str, default):
    """
    Safely read optional config values.
    This keeps ingest.py working even if a config value has not been added yet.
    """
    return getattr(config, name, default)


def get_ticker_metadata(tickers: list[str]) -> pd.DataFrame:
    """
    Download simple ticker metadata from yfinance.

    If metadata fails because of rate limiting, return a minimal fallback row
    so the rest of the DuckDB pipeline can still run.
    """
    rows = []

    fallback_metadata = {
        "SPY": {
            "exchange": "PCX",
            "quote_type": "ETF",
            "currency": "USD",
            "timezone": "America/New_York",
            "short_name": "SPDR S&P 500 ETF Trust",
        },
        "GLD": {
            "exchange": "PCX",
            "quote_type": "ETF",
            "currency": "USD",
            "timezone": "America/New_York",
            "short_name": "SPDR Gold Shares",
        },
        "TLT": {
            "exchange": "NGM",
            "quote_type": "ETF",
            "currency": "USD",
            "timezone": "America/New_York",
            "short_name": "iShares 20+ Year Treasury Bond ETF",
        },
        "MU": {
            "exchange": "NMS",
            "quote_type": "EQUITY",
            "currency": "USD",
            "timezone": "America/New_York",
            "short_name": "Micron Technology, Inc.",
        },
        "NKE": {
            "exchange": "NYQ",
            "quote_type": "EQUITY",
            "currency": "USD",
            "timezone": "America/New_York",
            "short_name": "Nike, Inc.",
        },
        "RPI.L": {
            "exchange": "LSE",
            "quote_type": "EQUITY",
            "currency": "GBP",
            "timezone": "Europe/London",
            "short_name": "Raspberry Pi Holdings plc",
        },
    }

    for ticker in tickers:
        print(f"[START] Downloading metadata for {ticker}")

        try:
            yf_ticker = yf.Ticker(ticker)
            info = yf_ticker.info

            rows.append(
                {
                    "ticker": ticker,
                    "exchange": info.get("exchange"),
                    "quote_type": info.get("quoteType"),
                    "currency": info.get("currency"),
                    "timezone": info.get("exchangeTimezoneName"),
                    "short_name": info.get("shortName"),
                }
            )

        except Exception as e:
            print(f"[WARNING] Metadata download failed for {ticker}: {e}")
            print(f"[INFO] Using fallback metadata for {ticker}")

            fallback = fallback_metadata.get(
                ticker,
                {
                    "exchange": "UNKNOWN",
                    "quote_type": "UNKNOWN",
                    "currency": "UNKNOWN",
                    "timezone": "UNKNOWN",
                    "short_name": ticker,
                },
            )

            rows.append(
                {
                    "ticker": ticker,
                    "exchange": fallback["exchange"],
                    "quote_type": fallback["quote_type"],
                    "currency": fallback["currency"],
                    "timezone": fallback["timezone"],
                    "short_name": fallback["short_name"],
                }
            )

    return pd.DataFrame(rows)


def save_metadata(metadata_df: pd.DataFrame) -> None:
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    metadata_df.to_csv(METADATA_FILE, index=False)
    print(f"[DONE] Saved metadata to: {METADATA_FILE}")


def _generate_sample_prices(
    tickers: list[str],
    start_date: str,
    end_date: str | None = None,
) -> pd.DataFrame:
    """
    Generate deterministic sample OHLCV data.

    This is only used when yfinance is rate-limited.
    The source column clearly labels the data as sample_generated.
    """
    print("[START] Generating sample market data fallback")

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date) if end_date else pd.Timestamp.today().normalize()

    dates = pd.bdate_range(start=start, end=end)

    if dates.empty:
        raise ValueError("Sample data generation failed because date range is empty.")

    rows = []
    downloaded_at = datetime.now(timezone.utc).isoformat()

    for ticker in tickers:
        seed = sum(ord(char) for char in ticker)
        rng = np.random.default_rng(seed)

        n = len(dates)
        starting_price = rng.uniform(50, 300)

        daily_returns = rng.normal(loc=0.0003, scale=0.015, size=n)
        adj_close = starting_price * np.cumprod(1 + daily_returns)

        close = adj_close * (1 + rng.normal(0, 0.002, size=n))
        open_price = close * (1 + rng.normal(0, 0.005, size=n))

        high = np.maximum(open_price, close) * (1 + rng.uniform(0, 0.02, size=n))
        low = np.minimum(open_price, close) * (1 - rng.uniform(0, 0.02, size=n))

        volume = rng.integers(500_000, 50_000_000, size=n)

        ticker_df = pd.DataFrame(
            {
                "Date": dates,
                "Open": open_price,
                "High": high,
                "Low": low,
                "Close": close,
                "Adj Close": adj_close,
                "Volume": volume,
                "ticker": ticker,
                "downloaded_at": downloaded_at,
                "source": "sample_generated",
            }
        )

        rows.append(ticker_df)

    sample_df = pd.concat(rows, ignore_index=True)

    print(f"[DONE] Generated {len(sample_df):,} sample rows")
    return sample_df


def _load_cached_raw_prices() -> pd.DataFrame | None:
    """
    Load previously saved raw prices if they exist.
    This lets the project run even when yfinance is temporarily blocked.
    """
    if RAW_PRICES_FILE.exists():
        print(f"[INFO] Using cached raw prices from {RAW_PRICES_FILE}")
        return pd.read_csv(RAW_PRICES_FILE)

    return None


def download_prices(tickers: list[str]) -> pd.DataFrame:
    """
    Download prices from yfinance with retry logic.

    If yfinance is rate-limited and no data is downloaded, this function can:
    1. use a cached raw CSV if available, or
    2. generate clearly-labelled sample data for local demo reliability.
    """
    all_data = []

    retries = _get_config_value("DOWNLOAD_RETRIES", 3)
    sleep_seconds = _get_config_value("DOWNLOAD_SLEEP_SECONDS", 8)
    use_cached = _get_config_value("USE_CACHED_RAW_IF_DOWNLOAD_FAILS", True)
    use_sample = _get_config_value("USE_SAMPLE_DATA_IF_DOWNLOAD_FAILS", True)

    for ticker in tickers:
        print(f"[START] Downloading prices for {ticker}")

        ticker_df = pd.DataFrame()

        for attempt in range(1, retries + 1):
            try:
                print(f"[INFO] Attempt {attempt}/{retries} for {ticker}")

                ticker_df = yf.download(
                    ticker,
                    start=START_DATE,
                    end=END_DATE,
                    progress=False,
                    auto_adjust=False,
                    multi_level_index=False,
                    threads=False,
                )

                if not ticker_df.empty:
                    break

                print(f"[WARNING] Empty response for {ticker}")

            except Exception as e:
                print(f"[WARNING] Download failed for {ticker}: {e}")

            if attempt < retries:
                pause = sleep_seconds * attempt + random.uniform(0, 3)
                print(f"[INFO] Pausing before retry...")
                time.sleep(pause)

        if ticker_df.empty:
            print(f"[WARNING] No data returned for {ticker}")
            continue

        ticker_df = ticker_df.reset_index()
        ticker_df["ticker"] = ticker
        ticker_df["downloaded_at"] = datetime.now(timezone.utc).isoformat()
        ticker_df["source"] = "yfinance"

        all_data.append(ticker_df)

        pause = sleep_seconds + random.uniform(0, 3)
        print(f"[INFO] Pausing before next ticker...")
        time.sleep(pause)

    if all_data:
        prices_df = pd.concat(all_data, ignore_index=True)
        print(f"[DONE] Downloaded {len(prices_df):,} yfinance rows")
        return prices_df

    print("[WARNING] No yfinance data was downloaded.")

    if use_cached:
        cached_df = _load_cached_raw_prices()
        if cached_df is not None and not cached_df.empty:
            print(f"[DONE] Loaded {len(cached_df):,} cached rows")
            return cached_df

    if use_sample:
        print("[INFO] Falling back to sample-generated data")
        return _generate_sample_prices(TICKERS, START_DATE, END_DATE)

    raise ValueError(
        "No price data was downloaded. "
        "Check tickers, dates, internet connection, or enable sample fallback."
    )


def save_raw_prices(raw_prices_df: pd.DataFrame) -> None:
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    raw_prices_df.to_csv(RAW_PRICES_FILE, index=False)
    print(f"[DONE] Saved raw data to: {RAW_PRICES_FILE}")


def main() -> None:
    create_tables()

    prices = download_prices(TICKERS)
    save_raw_prices(prices)
    insert_raw_prices(prices)

    print("\n[INFO] Price download/load complete")
    print(f"[INFO] Rows available: {len(prices):,}")
    print(f"[INFO] Tickers: {prices['ticker'].unique().tolist()}")

    date_col = "Date" if "Date" in prices.columns else "date"
    print(f"[INFO] Date range: {prices[date_col].min()} to {prices[date_col].max()}")

    metadata = get_ticker_metadata(TICKERS)
    save_metadata(metadata)
    insert_metadata(metadata)

    print("\n[DONE] Ingestion complete")


if __name__ == "__main__":
    main()
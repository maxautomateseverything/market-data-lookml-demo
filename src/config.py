from pathlib import Path

# This assumes config.py lives inside src/
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

RAW_PRICES_FILE = RAW_DATA_DIR / "prices_raw.csv"
METADATA_FILE = RAW_DATA_DIR / "metadata.csv"
DATABASE_PATH = DATA_DIR / "market_data.duckdb"

# Edit this list if you want different assets.
# These are a mix of ETFs, equities, and a London-listed ticker to show multi-market handling.
TICKERS = ["SPY", "GLD", "TLT", "MU", "NKE", "RPI.L"]
START_DATE = "2018-01-01"
END_DATE = None

DOWNLOAD_RETRIES = 1
DOWNLOAD_SLEEP_SECONDS = 0

USE_CACHED_RAW_IF_DOWNLOAD_FAILS = True
USE_SAMPLE_DATA_IF_DOWNLOAD_FAILS = True
FORCE_SAMPLE_DATA = False

EXPECTED_COLUMNS = [
    "date",
    "ticker",
    "open",
    "high",
    "low",
    "close",
    "adj_close",
    "volume",
    "downloaded_at",
    "source",
]

NON_NULL_COLS = ["date", "ticker", "open", "high", "low", "close", "adj_close", "volume"]
DUPLICATE_KEY_COLS = ["date", "ticker"]
ALLOW_ZERO_COLS = ["volume"]
NON_ZERO_COLS = ["open", "high", "low", "close", "adj_close"]

TICKER_COL = "ticker"
DATE_COL = "date"
EARLIEST_FIRST = True

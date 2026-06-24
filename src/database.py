from pathlib import Path

import duckdb
import pandas as pd

from src.config import DATABASE_PATH, DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR


def get_connection() -> duckdb.DuckDBPyConnection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(DATABASE_PATH))


def table_exists(table_name: str) -> bool:
    with get_connection() as con:
        return con.execute(
            """
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_name = ?
            """,
            [table_name],
        ).fetchone()[0] > 0


def create_tables() -> None:
    print("[START] Creating database tables")

    with get_connection() as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS raw_prices (
                date DATE,
                ticker VARCHAR,
                open DOUBLE,
                high DOUBLE,
                low DOUBLE,
                close DOUBLE,
                adj_close DOUBLE,
                volume BIGINT,
                downloaded_at TIMESTAMP,
                source VARCHAR,
                UNIQUE(date, ticker, source)
            )
            """
        )

        con.execute(
            """
            CREATE TABLE IF NOT EXISTS ticker_metadata (
                ticker VARCHAR,
                exchange VARCHAR,
                quote_type VARCHAR,
                currency VARCHAR,
                timezone VARCHAR,
                short_name VARCHAR,
                UNIQUE(ticker)
            )
            """
        )

        con.execute(
            """
            CREATE TABLE IF NOT EXISTS clean_prices (
                date DATE,
                ticker VARCHAR,
                open DOUBLE,
                high DOUBLE,
                low DOUBLE,
                close DOUBLE,
                adj_close DOUBLE,
                volume BIGINT,
                downloaded_at TIMESTAMP,
                source VARCHAR,
                UNIQUE(date, ticker)
            )
            """
        )

    print("[DONE] Database tables ready")


def insert_metadata(metadata_df: pd.DataFrame) -> None:
    if metadata_df.empty:
        print("[INFO] No metadata to insert")
        return

    columns = ["ticker", "exchange", "quote_type", "currency", "timezone", "short_name"]
    df = metadata_df.copy()
    for col in columns:
        if col not in df.columns:
            df[col] = None
    df = df[columns]

    with get_connection() as con:
        con.register("df", df)
        con.execute(
            """
            INSERT INTO ticker_metadata BY NAME
            SELECT * FROM df
            ON CONFLICT (ticker) DO UPDATE SET
                exchange = EXCLUDED.exchange,
                quote_type = EXCLUDED.quote_type,
                currency = EXCLUDED.currency,
                timezone = EXCLUDED.timezone,
                short_name = EXCLUDED.short_name
            """
        )

    print(f"[DONE] Inserted/updated {len(df):,} metadata rows")


def insert_raw_prices(raw_prices_df: pd.DataFrame) -> None:
    if raw_prices_df.empty:
        print("[INFO] No raw prices to insert")
        return

    df = raw_prices_df.copy()
    df = df.rename(
        columns={
            "Date": "date",
            "Adj Close": "adj_close",
            "Close": "close",
            "High": "high",
            "Low": "low",
            "Open": "open",
            "Volume": "volume",
        }
    )

    required_columns = [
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

    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns for raw_prices: {missing_columns}")

    df = df[required_columns]
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["downloaded_at"] = pd.to_datetime(df["downloaded_at"])

    with get_connection() as con:
        con.register("df", df)
        con.execute(
            """
            INSERT INTO raw_prices BY NAME
            SELECT * FROM df
            ON CONFLICT (date, ticker, source) DO UPDATE SET
                open = EXCLUDED.open,
                high = EXCLUDED.high,
                low = EXCLUDED.low,
                close = EXCLUDED.close,
                adj_close = EXCLUDED.adj_close,
                volume = EXCLUDED.volume,
                downloaded_at = EXCLUDED.downloaded_at
            """
        )

    print(f"[DONE] Inserted/updated {len(df):,} raw price rows")


def insert_clean_prices(cleaned_df: pd.DataFrame) -> None:
    if cleaned_df.empty:
        print("[INFO] No clean prices to insert")
        return

    required_columns = [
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

    df = cleaned_df.copy()
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns for clean_prices: {missing_columns}")

    df = df[required_columns]
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["downloaded_at"] = pd.to_datetime(df["downloaded_at"])

    with get_connection() as con:
        con.register("df", df)
        con.execute(
            """
            INSERT INTO clean_prices BY NAME
            SELECT * FROM df
            ON CONFLICT (date, ticker) DO UPDATE SET
                open = EXCLUDED.open,
                high = EXCLUDED.high,
                low = EXCLUDED.low,
                close = EXCLUDED.close,
                adj_close = EXCLUDED.adj_close,
                volume = EXCLUDED.volume,
                downloaded_at = EXCLUDED.downloaded_at,
                source = EXCLUDED.source
            """
        )

    print(f"[DONE] Inserted/updated {len(df):,} clean price rows")


def read_table(table_name: str) -> pd.DataFrame:
    with get_connection() as con:
        return con.execute(f"SELECT * FROM {table_name}").fetchdf()


def read_query(sql: str) -> pd.DataFrame:
    with get_connection() as con:
        return con.execute(sql).fetchdf()


def run_sql_file(sql_path: str | Path) -> pd.DataFrame | None:
    path = Path(sql_path)
    if not path.exists():
        raise FileNotFoundError(f"SQL file not found: {path}")

    with get_connection() as con:
        result = con.execute(path.read_text())
        try:
            return result.fetchdf()
        except Exception:
            return None

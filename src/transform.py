import pandas as pd

from src.config import (
    ALLOW_ZERO_COLS,
    DATE_COL,
    DUPLICATE_KEY_COLS,
    EARLIEST_FIRST,
    EXPECTED_COLUMNS,
    NON_NULL_COLS,
    NON_ZERO_COLS,
    START_DATE,
    TICKER_COL,
    TICKERS,
)
from src.database import insert_clean_prices, read_table


def column_validation(df: pd.DataFrame, expected_columns: list[str]) -> None:
    print("[START] Column validation")
    missing_columns = [column for column in expected_columns if column not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing expected columns: {missing_columns}")
    print("[DONE] Column validation passed")


def date_validation(df: pd.DataFrame, start_date_string: str) -> pd.DataFrame:
    print("[START] Date validation")
    raw_df = df.copy()
    original_rows = len(raw_df)
    start_date = pd.to_datetime(start_date_string)

    raw_df["date"] = pd.to_datetime(raw_df["date"], errors="coerce")
    cleaned_df = raw_df[raw_df["date"] >= start_date].copy()

    print(f"[INFO] Rows dropped in date validation: {original_rows - len(cleaned_df):,}")
    return cleaned_df


def drop_missing(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    print("[START] Missing value validation")
    raw_df = df.copy()
    original_rows = len(raw_df)

    not_missing = raw_df[columns].notna().all(axis=1)
    not_blank = raw_df[columns].apply(
        lambda col: col.map(lambda value: not isinstance(value, str) or value.strip() != "")
    ).all(axis=1)

    cleaned_df = raw_df[not_missing & not_blank].copy()
    print(f"[INFO] Rows dropped for missing values: {original_rows - len(cleaned_df):,}")
    return cleaned_df


def drop_duplicates(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    print("[START] Duplicate validation")
    raw_df = df.copy()
    original_rows = len(raw_df)

    raw_df["downloaded_at"] = pd.to_datetime(raw_df["downloaded_at"], errors="coerce")
    cleaned_df = (
        raw_df.sort_values("downloaded_at", ascending=False)
        .drop_duplicates(subset=columns, keep="first")
        .copy()
    )

    print(f"[INFO] Duplicate rows dropped: {original_rows - len(cleaned_df):,}")
    return cleaned_df


def ticker_validation(df: pd.DataFrame, expected_tickers: list[str]) -> pd.DataFrame:
    print("[START] Ticker validation")
    raw_df = df.copy()
    actual_tickers = set(raw_df["ticker"].dropna().unique())
    expected_tickers_set = set(expected_tickers)

    missing_tickers = sorted(expected_tickers_set - actual_tickers)
    if missing_tickers:
        print(f"[WARNING] Expected tickers missing from data: {missing_tickers}")

    cleaned_df = raw_df[raw_df["ticker"].isin(expected_tickers)].copy()
    print(f"[INFO] Rows after ticker validation: {len(cleaned_df):,}")
    return cleaned_df


def sanity_check(df: pd.DataFrame, non_zero_cols: list[str], allow_zero_cols: list[str]) -> pd.DataFrame:
    print("[START] Price and volume sanity checks")
    raw_df = df.copy()
    original_rows = len(raw_df)

    allow_zero = (raw_df[allow_zero_cols] >= 0).all(axis=1)
    non_zero = (raw_df[non_zero_cols] > 0).all(axis=1)

    cleaned_df = raw_df[allow_zero & non_zero].copy()
    print(f"[INFO] Rows dropped in sanity checks: {original_rows - len(cleaned_df):,}")
    return cleaned_df


def ohlc_logic(df: pd.DataFrame) -> pd.DataFrame:
    print("[START] OHLC logic validation")
    raw_df = df.copy()
    original_rows = len(raw_df)

    rules = pd.DataFrame(
        {
            "high_gte_low": raw_df["high"] >= raw_df["low"],
            "high_gte_open": raw_df["high"] >= raw_df["open"],
            "high_gte_close": raw_df["high"] >= raw_df["close"],
            "low_lte_open": raw_df["low"] <= raw_df["open"],
            "low_lte_close": raw_df["low"] <= raw_df["close"],
        }
    )

    cleaned_df = raw_df[rules.all(axis=1)].copy()
    print(f"[INFO] Rows dropped by OHLC checks: {original_rows - len(cleaned_df):,}")
    return cleaned_df


def time_series_sort(df: pd.DataFrame, ticker_col: str, date_col: str, earliest_first: bool) -> pd.DataFrame:
    sorted_df = df.copy()
    sorted_df[date_col] = pd.to_datetime(sorted_df[date_col], errors="coerce")
    sorted_df = sorted_df.sort_values(
        by=[ticker_col, date_col],
        ascending=[True, earliest_first],
    ).reset_index(drop=True)
    return sorted_df


def reporting() -> None:
    clean_df = read_table("clean_prices")
    report = (
        clean_df.groupby("ticker")
        .agg(rows=("date", "count"), first_date=("date", "min"), last_date=("date", "max"))
        .reset_index()
    )
    print("\n[REPORT] Clean price coverage")
    print(report)


def main() -> None:
    raw_df = read_table("raw_prices")

    column_validation(raw_df, EXPECTED_COLUMNS)
    date_df = date_validation(raw_df, START_DATE)
    na_df = drop_missing(date_df, NON_NULL_COLS)
    dup_df = drop_duplicates(na_df, DUPLICATE_KEY_COLS)
    tck_df = ticker_validation(dup_df, TICKERS)
    san_df = sanity_check(tck_df, NON_ZERO_COLS, ALLOW_ZERO_COLS)
    ohlc_df = ohlc_logic(san_df)
    sort_df = time_series_sort(ohlc_df, TICKER_COL, DATE_COL, EARLIEST_FIRST)

    insert_clean_prices(sort_df)
    reporting()


if __name__ == "__main__":
    main()

CREATE OR REPLACE VIEW mart_daily_stock_metrics AS
WITH base AS (
    SELECT
        CAST(date AS DATE) AS trading_date,
        ticker,
        open,
        high,
        low,
        close,
        adj_close,
        volume,
        downloaded_at,
        source,
        LAG(adj_close) OVER (
            PARTITION BY ticker
            ORDER BY CAST(date AS DATE)
        ) AS previous_adj_close,
        FIRST_VALUE(adj_close) OVER (
            PARTITION BY ticker
            ORDER BY CAST(date AS DATE)
        ) AS first_adj_close,
        MAX(adj_close) OVER (
            PARTITION BY ticker
            ORDER BY CAST(date AS DATE)
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS peak_adj_close_to_date
    FROM clean_prices
), daily_metrics AS (
    SELECT
        *,
        CASE
            WHEN previous_adj_close IS NULL OR previous_adj_close = 0 THEN NULL
            ELSE (adj_close - previous_adj_close) / previous_adj_close
        END AS daily_return,
        CASE
            WHEN high IS NULL OR high = 0 THEN NULL
            ELSE (high - low) / high
        END AS intraday_range_pct,
        CASE
            WHEN first_adj_close IS NULL OR first_adj_close = 0 THEN NULL
            ELSE (adj_close / first_adj_close) - 1
        END AS cumulative_return,
        CASE
            WHEN peak_adj_close_to_date IS NULL OR peak_adj_close_to_date = 0 THEN NULL
            ELSE (adj_close / peak_adj_close_to_date) - 1
        END AS drawdown,
        close * volume AS traded_value
    FROM base
)
SELECT
    trading_date,
    ticker,
    open,
    high,
    low,
    close,
    adj_close,
    volume,
    downloaded_at,
    source,
    previous_adj_close,
    daily_return,
    intraday_range_pct,
    cumulative_return,
    drawdown,
    traded_value,
    AVG(daily_return) OVER (
        PARTITION BY ticker
        ORDER BY trading_date
        ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
    ) AS rolling_30d_avg_return,
    STDDEV_SAMP(daily_return) OVER (
        PARTITION BY ticker
        ORDER BY trading_date
        ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
    ) AS rolling_30d_volatility
FROM daily_metrics;

CREATE OR REPLACE VIEW mart_ticker_summary AS
WITH ranked AS (
    SELECT
        m.*,
        ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY trading_date DESC) AS latest_row
    FROM mart_daily_stock_metrics AS m
)
SELECT
    r.ticker,
    tm.exchange,
    tm.quote_type,
    tm.currency,
    tm.short_name,
    MIN(r.trading_date) AS first_trading_date,
    MAX(r.trading_date) AS latest_trading_date,
    COUNT(*) AS trading_days,
    AVG(r.daily_return) AS avg_daily_return,
    STDDEV_SAMP(r.daily_return) AS daily_return_volatility,
    AVG(r.rolling_30d_volatility) AS avg_rolling_30d_volatility,
    SUM(r.volume) AS total_volume,
    SUM(r.traded_value) AS total_traded_value,
    MAX(r.close) AS max_close,
    MIN(r.close) AS min_close,
    MAX(CASE WHEN r.latest_row = 1 THEN r.close END) AS latest_close,
    MAX(CASE WHEN r.latest_row = 1 THEN r.cumulative_return END) AS latest_cumulative_return,
    MIN(r.drawdown) AS max_drawdown
FROM ranked AS r
LEFT JOIN ticker_metadata AS tm
    ON r.ticker = tm.ticker
GROUP BY
    r.ticker,
    tm.exchange,
    tm.quote_type,
    tm.currency,
    tm.short_name;

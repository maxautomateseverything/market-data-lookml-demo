-- Example 1: ticker-level summary
SELECT
    ticker,
    currency,
    trading_days,
    latest_close,
    avg_daily_return,
    daily_return_volatility,
    latest_cumulative_return,
    max_drawdown
FROM mart_ticker_summary
ORDER BY latest_cumulative_return DESC;

-- Example 2: latest daily metrics for each ticker
SELECT
    ticker,
    trading_date,
    close,
    daily_return,
    rolling_30d_volatility,
    drawdown,
    volume
FROM mart_daily_stock_metrics
QUALIFY ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY trading_date DESC) = 1
ORDER BY ticker;

-- Example 3: largest positive daily moves
SELECT
    ticker,
    trading_date,
    close,
    daily_return,
    volume
FROM mart_daily_stock_metrics
WHERE daily_return IS NOT NULL
ORDER BY daily_return DESC
LIMIT 10;

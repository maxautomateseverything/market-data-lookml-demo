CREATE OR REPLACE VIEW data_quality_checks AS
SELECT
    'clean_prices_null_date_or_ticker' AS check_name,
    COUNT(*) AS failed_rows,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM clean_prices
WHERE date IS NULL OR ticker IS NULL

UNION ALL

SELECT
    'clean_prices_duplicate_ticker_date' AS check_name,
    COUNT(*) AS failed_rows,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM (
    SELECT date, ticker, COUNT(*) AS row_count
    FROM clean_prices
    GROUP BY date, ticker
    HAVING COUNT(*) > 1
)

UNION ALL

SELECT
    'clean_prices_negative_volume' AS check_name,
    COUNT(*) AS failed_rows,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM clean_prices
WHERE volume < 0

UNION ALL

SELECT
    'clean_prices_non_positive_prices' AS check_name,
    COUNT(*) AS failed_rows,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM clean_prices
WHERE open <= 0 OR high <= 0 OR low <= 0 OR close <= 0 OR adj_close <= 0

UNION ALL

SELECT
    'clean_prices_invalid_ohlc_logic' AS check_name,
    COUNT(*) AS failed_rows,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM clean_prices
WHERE high < low OR high < open OR high < close OR low > open OR low > close

UNION ALL

SELECT
    'mart_daily_stock_metrics_missing_returns_after_first_day' AS check_name,
    COUNT(*) AS failed_rows,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status
FROM (
    SELECT
        ticker,
        trading_date,
        daily_return,
        ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY trading_date) AS row_num
    FROM mart_daily_stock_metrics
)
WHERE row_num > 1 AND daily_return IS NULL;

SELECT *
FROM data_quality_checks
ORDER BY status, check_name;

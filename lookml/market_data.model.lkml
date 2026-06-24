connection: "demo_connection"

include: "/views/*.view.lkml"

explore: daily_stock_metrics {
  label: "Daily Stock Metrics"
  description: "Explore for analysing cleaned market data, daily returns, rolling volatility, traded value, and drawdown."
}

explore: ticker_summary {
  label: "Ticker Summary"
  description: "Ticker-level summary metrics for comparing returns, volatility, volume, and drawdowns across assets."
}

explore: data_quality_checks {
  label: "Data Quality Checks"
  description: "Simple operational checks for monitoring data quality in the local analytics pipeline."
}

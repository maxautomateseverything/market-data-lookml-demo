view: daily_stock_metrics {
  sql_table_name: mart_daily_stock_metrics ;;

  dimension: ticker {
    type: string
    sql: ${TABLE}.ticker ;;
    description: "Ticker symbol for the chosen asset."
  }

  dimension_group: trading {
    type: time
    timeframes: [raw, date, week, month, quarter, year]
    sql: ${TABLE}.trading_date ;;
    description: "Trading date for the price observation."
  }

  dimension: close_price {
    type: number
    sql: ${TABLE}.close ;;
    value_format_name: decimal_2
  }

  dimension: adjusted_close_price {
    type: number
    sql: ${TABLE}.adj_close ;;
    value_format_name: decimal_2
  }

  dimension: daily_return {
    type: number
    sql: ${TABLE}.daily_return ;;
    value_format_name: percent_2
    description: "Daily return calculated from adjusted close prices."
  }

  dimension: intraday_range_pct {
    type: number
    sql: ${TABLE}.intraday_range_pct ;;
    value_format_name: percent_2
    description: "High-low daily range as a percentage of the daily high."
  }

  dimension: rolling_30d_avg_return {
    type: number
    sql: ${TABLE}.rolling_30d_avg_return ;;
    value_format_name: percent_2
  }

  dimension: rolling_30d_volatility {
    type: number
    sql: ${TABLE}.rolling_30d_volatility ;;
    value_format_name: percent_2
  }

  dimension: cumulative_return {
    type: number
    sql: ${TABLE}.cumulative_return ;;
    value_format_name: percent_2
  }

  dimension: drawdown {
    type: number
    sql: ${TABLE}.drawdown ;;
    value_format_name: percent_2
  }

  dimension: traded_value {
    type: number
    sql: ${TABLE}.traded_value ;;
    value_format_name: decimal_0
  }

  measure: trading_days {
    type: count_distinct
    sql: ${TABLE}.trading_date ;;
  }

  measure: average_close_price {
    type: average
    sql: ${TABLE}.close ;;
    value_format_name: decimal_2
  }

  measure: average_daily_return {
    type: average
    sql: ${TABLE}.daily_return ;;
    value_format_name: percent_2
  }

  measure: average_30d_volatility {
    type: average
    sql: ${TABLE}.rolling_30d_volatility ;;
    value_format_name: percent_2
  }

  measure: total_volume {
    type: sum
    sql: ${TABLE}.volume ;;
    value_format_name: decimal_0
  }

  measure: total_traded_value {
    type: sum
    sql: ${TABLE}.traded_value ;;
    value_format_name: decimal_0
  }

  measure: max_drawdown {
    type: min
    sql: ${TABLE}.drawdown ;;
    value_format_name: percent_2
  }
}

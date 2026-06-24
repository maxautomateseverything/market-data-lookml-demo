view: ticker_summary {
  sql_table_name: mart_ticker_summary ;;

  dimension: ticker {
    primary_key: yes
    type: string
    sql: ${TABLE}.ticker ;;
  }

  dimension: exchange {
    type: string
    sql: ${TABLE}.exchange ;;
  }

  dimension: currency {
    type: string
    sql: ${TABLE}.currency ;;
  }

  dimension: short_name {
    type: string
    sql: ${TABLE}.short_name ;;
  }

  dimension_group: first_trading {
    type: time
    timeframes: [date, week, month, year]
    sql: ${TABLE}.first_trading_date ;;
  }

  dimension_group: latest_trading {
    type: time
    timeframes: [date, week, month, year]
    sql: ${TABLE}.latest_trading_date ;;
  }

  dimension: latest_close {
    type: number
    sql: ${TABLE}.latest_close ;;
    value_format_name: decimal_2
  }

  dimension: latest_cumulative_return {
    type: number
    sql: ${TABLE}.latest_cumulative_return ;;
    value_format_name: percent_2
  }

  dimension: max_drawdown {
    type: number
    sql: ${TABLE}.max_drawdown ;;
    value_format_name: percent_2
  }

  measure: ticker_count {
    type: count
  }

  measure: average_daily_return {
    type: average
    sql: ${TABLE}.avg_daily_return ;;
    value_format_name: percent_2
  }

  measure: average_return_volatility {
    type: average
    sql: ${TABLE}.daily_return_volatility ;;
    value_format_name: percent_2
  }

  measure: total_volume {
    type: sum
    sql: ${TABLE}.total_volume ;;
    value_format_name: decimal_0
  }

  measure: total_traded_value {
    type: sum
    sql: ${TABLE}.total_traded_value ;;
    value_format_name: decimal_0
  }
}

view: data_quality_checks {
  sql_table_name: data_quality_checks ;;

  dimension: check_name {
    primary_key: yes
    type: string
    sql: ${TABLE}.check_name ;;
  }

  dimension: status {
    type: string
    sql: ${TABLE}.status ;;
  }

  dimension: failed_rows {
    type: number
    sql: ${TABLE}.failed_rows ;;
  }

  measure: checks {
    type: count
  }

  measure: failed_checks {
    type: count
    filters: [status: "FAIL"]
  }

  measure: total_failed_rows {
    type: sum
    sql: ${TABLE}.failed_rows ;;
  }
}

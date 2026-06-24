from src.database import run_sql_file


def main() -> None:
    print("[START] Running SQL quality checks")
    results = run_sql_file("sql/02_quality_checks.sql")
    if results is not None:
        print(results.to_string(index=False))
    print("[DONE] Quality checks complete")


if __name__ == "__main__":
    main()

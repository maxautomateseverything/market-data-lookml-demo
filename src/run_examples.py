from src.database import run_sql_file


def main() -> None:
    print("[START] Running example analytics queries")
    results = run_sql_file("sql/03_example_queries.sql")
    if results is not None:
        print(results.to_string(index=False))
    print("[DONE] Example queries complete")


if __name__ == "__main__":
    main()

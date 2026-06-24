from src.database import run_sql_file


def main() -> None:
    print("[START] Building analytics marts")
    run_sql_file("sql/01_create_marts.sql")
    print("[DONE] Analytics marts built")


if __name__ == "__main__":
    main()

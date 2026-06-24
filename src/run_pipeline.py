from src import build_marts, ingest, run_quality_checks, transform


def main() -> None:
    ingest.main()
    transform.main()
    build_marts.main()
    run_quality_checks.main()
    print("\n[DONE] Full market analytics pipeline completed successfully")


if __name__ == "__main__":
    main()

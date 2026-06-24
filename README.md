# Market Data LookML Demo

A self-directed analytics engineering project using Python, yfinance, DuckDB, SQL transformations, and a LookML-style semantic layer.

## Why I built this

This project was created to strengthen and demonstrate LookML fundamentals for analytics engineering and data science roles. The runnable pipeline uses free local tools, while the LookML files show how the transformed analytics marts could be modelled in a Looker-style semantic layer.

## Project overview

The project takes raw financial market data from yfinance, cleans and validates it, loads it into DuckDB, creates analytics marts, runs data quality checks, and defines LookML-style views and explores for BI reporting.

```text
yfinance → raw prices → DuckDB raw tables → clean prices → SQL marts → LookML-style semantic model
```

## Tools used

- Python
- pandas
- yfinance
- DuckDB
- SQL
- LookML-style modelling
- Streamlit, optional local dashboard
- Miniconda

## Business questions

The project is designed around questions that a product analytics or analytics engineering team might ask about market data:

1. Which tickers have had the strongest cumulative return?
2. Which assets show the highest daily volatility?
3. What are the latest close prices and drawdowns by ticker?
4. Are there data quality issues in the cleaned market data?
5. How can cleaned SQL marts be exposed as reusable BI metrics?

## Data pipeline

1. Download daily OHLCV market data from yfinance.
2. Save raw CSV extracts locally.
3. Insert raw prices and ticker metadata into DuckDB.
4. Validate the raw data.
5. Remove invalid dates, missing values, duplicates, impossible prices, and invalid OHLC rows.
6. Insert cleaned rows into `clean_prices`.
7. Build analytics marts:
   - `mart_daily_stock_metrics`
   - `mart_ticker_summary`
8. Run SQL data quality checks.
9. Define LookML-style views and explores on top of the marts.

## Metrics modelled

- Daily return
- Cumulative return
- Intraday range percentage
- Rolling 30-day average return
- Rolling 30-day volatility
- Drawdown
- Maximum drawdown
- Total volume
- Traded value
- Latest close price

## Folder structure

```text
market-data-lookml-demo/
├── app.py
├── environment.yml
├── README.md
├── data/
│   ├── raw/
│   └── processed/
├── src/
│   ├── config.py
│   ├── database.py
│   ├── ingest.py
│   ├── transform.py
│   ├── build_marts.py
│   ├── run_quality_checks.py
│   ├── run_examples.py
│   └── run_pipeline.py
├── sql/
│   ├── 01_create_marts.sql
│   ├── 02_quality_checks.sql
│   └── 03_example_queries.sql
└── lookml/
    ├── market_data.model.lkml
    └── views/
        ├── daily_stock_metrics.view.lkml
        ├── ticker_summary.view.lkml
        └── data_quality_checks.view.lkml
```

## Setup

Create and activate the Conda environment:

```bash
conda env create -f environment.yml
conda activate market-lookml-demo
```

Or, if the environment already exists:

```bash
conda activate market-lookml-demo
```

## How to run

Run the full pipeline:

```bash
python -m src.run_pipeline
```

This will:

1. Create the DuckDB tables.
2. Download market data from yfinance.
3. Insert raw data into DuckDB.
4. Clean and validate the data.
5. Build analytics marts.
6. Run SQL quality checks.

You can also run each step separately:

```bash
python -m src.ingest
python -m src.transform
python -m src.build_marts
python -m src.run_quality_checks
python -m src.run_examples
```

## Optional dashboard

After the pipeline has run successfully, launch the local Streamlit dashboard:

```bash
streamlit run app.py
```

## LookML note

The LookML files are included as a semantic-layer modelling demo. They are not executed directly in DuckDB. In a real Looker environment, the model would connect to a supported database connection and expose the SQL marts through explores, dimensions, and measures.

## LookML concepts demonstrated

- Model file
- View files
- Explores
- Dimensions
- Dimension groups
- Measures
- Filtered measures
- Descriptions and business-friendly labels
- Data quality monitoring view

## Example CV wording

Built a local analytics engineering demo using Python, yfinance, DuckDB, SQL, and LookML-style modelling. Created a market-data ETL pipeline, transformed cleaned data into analytics marts, added SQL data quality checks, and modelled reusable BI metrics such as daily return, cumulative return, volatility, volume, and drawdown.

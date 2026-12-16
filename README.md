
# Daily Job Market Data Pipeline

An end-to-end data engineering project that extracts remote job postings from the Himalayas API, stores raw JSON data, loads records into Snowflake, and transforms them into analytics-ready datasets using dbt.

Apache Airflow orchestrates the pipeline, while Docker provides a reproducible execution environment.

## Architecture

```text
            Himalayas Jobs API
                    |
                    v
            Python Extraction
                    |
                    v
              Raw JSON Files
                    |
                    v
             Snowflake RAW
                    |
                    v
             dbt STAGING
                    |
                    v
              dbt MARTS
                    |
                    v
           Data Quality Tests
```

**Orchestration:** Apache Airflow

**Execution environment:** Docker Compose

**Data warehouse:** Snowflake

**Transformations:** dbt

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | API extraction, JSON storage and data loading |
| Requests | HTTP requests to the Himalayas API |
| Snowflake | Cloud data warehouse |
| SQL | Data transformation and analytical queries |
| dbt | Data modeling and quality testing |
| Apache Airflow | Workflow orchestration and scheduling |
| Docker | Containerized execution environment |
| PostgreSQL | Airflow metadata database |
| Redis | Celery message broker |
| Pytest | Python unit testing |
| Git & GitHub | Version control |

## Pipeline Workflow

The Airflow DAG is named `daily_job_market_pipeline`.

It executes three tasks sequentially:

### 1. Extract and Load

**Task:** `extract_and_load_jobs`

- Connects to the Himalayas Jobs API.
- Retrieves three pages containing up to 20 job postings each.
- Saves the extracted records in timestamped JSON files.
- Loads the records into `JOB_MARKET_DB.RAW.JOB_POSTINGS`.
- Associates each extraction batch with a unique batch identifier.

Entry point:

```bash
python -m src.run_pipeline
```

### 2. dbt Transformations

**Task:** `dbt_run`

Transforms raw Snowflake data into staging and analytical models.

**STAGING models:**
- `stg_himalayas_jobs`
- `int_job_seniority`

**MARTS models:**
- `dim_jobs`
- `mart_salary_analysis`
- `mart_daily_job_trends`
- `mart_jobs_by_company`
- `mart_jobs_by_seniority`

The transformations prepare structured datasets for job market analysis, including salary information, hiring trends, company-level statistics and job seniority.

### 3. Data Quality Testing

**Task:** `dbt_test`

Executes 23 dbt tests covering:

- Primary identifier uniqueness.
- Required field validation using `not_null`.
- Accepted source values.
- Uniqueness of analytical dimensions.

If the dbt tests fail, Airflow marks the task as failed.

## Snowflake Data Warehouse

The project uses three logical schemas:

| Schema | Purpose |
|---|---|
| `RAW` | Original job posting records and JSON payloads |
| `STAGING` | Cleaned and structured intermediate datasets |
| `MARTS` | Analytics-ready tables |

The RAW layer preserves source records, while dbt models implement transformations for downstream analysis.

## Project Structure

```text
daily-job-market-pipeline/
|
|-- airflow/
|   |-- dags/
|   |   `-- daily_job_market_dag.py
|   |-- dbt/
|   |   `-- profiles.yml
|   |-- Dockerfile
|   |-- docker-compose.yaml
|   `-- worker-entrypoint.sh
|
|-- src/
|   |-- extract/
|   |   `-- himalayas_extractor.py
|   |-- load/
|   |   `-- snowflake_loader.py
|   |-- utils/
|   |   |-- raw_storage.py
|   |   |-- snowflake_connection.py
|   |   `-- logger.py
|   |-- run_extraction.py
|   `-- run_pipeline.py
|
|-- job_market_dbt/
|   `-- models/
|
|-- tests/
|-- data/
|   `-- raw/
|
|-- .env.example
|-- .gitignore
|-- requirements.txt
`-- README.md
```

Generated data, credentials, virtual environments and local Airflow logs are excluded from version control.

## Scheduling and Orchestration

The pipeline runs using Apache Airflow 3.1.7 and CeleryExecutor.

The DAG is configured with:

| Setting | Value |
|---|---|
| Schedule | Daily at 08:00 |
| Timezone | Europe/Athens |
| Catchup | Disabled |
| Maximum active runs | 1 |
| Task retries | 2 |
| Retry delay | 5 minutes |

The tasks execute in the following order:

```text
extract_and_load_jobs
        |
        v
      dbt_run
        |
        v
      dbt_test
```

The scheduler requires the Docker services to be running. In the local development setup, scheduled executions are not guaranteed while the host computer is powered off.

## Local Setup

### Requirements

- Python
- Docker Desktop
- Snowflake account
- Snowflake key-pair authentication
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/ChrisP1603/daily-job-market-pipeline.git
cd daily-job-market-pipeline
```

### 2. Configure Environment Variables

Use `.env.example` as a reference for the required environment variables.

Create a local `.env` file and configure the Snowflake connection details.

Never commit actual passwords, private keys or passphrases.

The Docker setup also expects a Snowflake private key at the host location configured in `airflow/docker-compose.yaml`.

### 3. Build the Airflow Docker Image

```bash
docker compose -f airflow/docker-compose.yaml build
```

### 4. Start the Services

```bash
docker compose -f airflow/docker-compose.yaml up -d
```

The required Snowflake key passphrase must be available in the shell environment before running Docker Compose.

### 5. Open Apache Airflow

Visit:

http://localhost:8080

Find the DAG:

`daily_job_market_pipeline`

You can trigger a manual run or enable the configured daily schedule.

### 6. Monitor Execution

Monitor the three Airflow tasks and inspect their logs.

A successful run should complete extraction, loading, transformations and data quality checks.

## Testing

### Python Tests

```bash
pytest
```

### dbt Models

From a configured dbt environment:

```bash
dbt run --project-dir job_market_dbt
```

### dbt Data Quality Tests

```bash
dbt test --project-dir job_market_dbt
```

## Verified Results

The pipeline has been successfully executed end to end using Apache Airflow.

| Metric | Verified result |
|---|---|
| Jobs extracted in the initial validated run | 60 |
| Records loaded into Snowflake RAW | 60 |
| dbt models executed | 7/7 successful |
| dbt data quality tests | 23/23 passed |
| Airflow tasks | 3/3 successful |

The three-task Airflow execution completed in approximately 1 minute and 25 seconds.

These results represent validated development runs, not a continuous production benchmark.

## Pipeline Screenshots

### Apache Airflow — Successful DAG Execution

All three Airflow tasks completed successfully: extraction and loading, dbt transformations, and data quality testing.

![Apache Airflow DAG](docs/images/airflow-dag.png)

### Snowflake — Raw Job Postings

Job postings extracted from the Himalayas API and loaded into the Snowflake RAW schema.

![Snowflake Query Results](docs/images/snowflake-results.png)

### dbt — Data Quality Tests

All 23 dbt tests passed successfully, validating the quality of the transformed datasets.

![dbt Test Results](docs/images/dbt-tests.png)

## Engineering Considerations

The project demonstrates:

- REST API ingestion with Python.
- Raw data preservation using JSON.
- Cloud data warehouse integration.
- Separation of RAW, STAGING and MARTS layers.
- SQL transformations with dbt.
- Automated data quality testing.
- Workflow dependencies, retries and scheduling.
- Containerized orchestration.
- Snowflake key-pair authentication.

## Future Improvements

- Implement job-level incremental processing across batches.
- Improve deduplication using job identifiers.
- Add monitoring and alerting for failed Airflow tasks.
- Optimize bulk loading performance into Snowflake.
- Introduce CI checks for Python and dbt.
- Add a Power BI dashboard for job market analytics.
- Move scheduling to an always-on environment.

## Project Status

The end-to-end pipeline has been validated successfully in a local Docker development environment.

**Status: Functional end-to-end data engineering pipeline.**

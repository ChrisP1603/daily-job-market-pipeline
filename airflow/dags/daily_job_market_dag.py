import pendulum
from datetime import datetime, timedelta

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


with DAG(
    dag_id="daily_job_market_pipeline",
    description="Daily Job Market ETL Pipeline: Himalayas API, Snowflake and dbt",
    schedule="0 8 * * *",
    start_date=pendulum.datetime(2026, 11, 19, tz="Europe/Athens"),
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "data_engineering",
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
    tags=["data-engineering", "snowflake", "dbt", "job-market"],
) as dag:

    # TASK 1: Extract jobs, save raw JSON and load into Snowflake RAW
    extract_and_load = BashOperator(
        task_id="extract_and_load_jobs",
        bash_command="python -m src.run_pipeline",
        cwd="/opt/project",
        env={
            "PYTHONPATH": "/opt/project",
        },
        append_env=True,
    )

    # TASK 2: Transform Snowflake data using dbt models
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=(
            "/opt/airflow/dbt-venv/bin/dbt run "
            "--project-dir /opt/project/job_market_dbt "
            "--log-path /tmp/dbt_logs "
            "--target-path /tmp/dbt_target"
        ),
        cwd="/tmp",
    )

    # TASK 3: Validate transformed data using dbt tests
    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=(
            "/opt/airflow/dbt-venv/bin/dbt test "
            "--project-dir /opt/project/job_market_dbt "
            "--log-path /tmp/dbt_logs "
            "--target-path /tmp/dbt_target"
        ),
        cwd="/tmp",
    )

    # Task execution order
    extract_and_load >> dbt_run >> dbt_test


FROM apache/airflow:3.1.7

USER airflow

# Airflow pipeline dependencies
RUN pip install --no-cache-dir \
    "apache-airflow==3.1.7" \
    "requests==2.34.2" \
    "snowflake-connector-python==5.2.0" \
    "python-dotenv==1.2.4"

# Separate environment for dbt v2
RUN python -m venv /opt/airflow/dbt-venv && \
    /opt/airflow/dbt-venv/bin/pip install --no-cache-dir \
    "dbt==2.0.11"

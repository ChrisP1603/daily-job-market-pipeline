
import os
import getpass
from pathlib import Path

import snowflake.connector
from dotenv import load_dotenv


load_dotenv()


def get_snowflake_connection():

    # Docker: use the private key path from environment variables.
    # Windows: fall back to the existing local key location.
    private_key_path = os.getenv("SNOWFLAKE_PRIVATE_KEY_PATH")

    if not private_key_path:
        local_app_data = os.environ["LOCALAPPDATA"]
        private_key_path = str(
            Path(local_app_data) / "SnowflakeKeys" / "job_market_private.p8"
        )

    if not Path(private_key_path).is_file():
        raise FileNotFoundError(
            f"Snowflake private key not found: {private_key_path}"
        )

    # Airflow: use a non-interactive passphrase.
    # Local Windows: prompt the user securely.
    passphrase = os.getenv("DBT_ENV_SECRET_KEY_PASSPHRASE")

    if passphrase is None:
        if os.getenv("AIRFLOW_HOME"):
            raise RuntimeError(
                "Snowflake private key passphrase is not configured."
            )

        passphrase = getpass.getpass(
            "Enter Snowflake private key passphrase: "
        )

    connection = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        authenticator="SNOWFLAKE_JWT",
        private_key_file=private_key_path,
        private_key_password=passphrase,
        role=os.environ["SNOWFLAKE_ROLE"],
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        database=os.environ["SNOWFLAKE_DATABASE"],
        schema=os.environ["SNOWFLAKE_SCHEMA"],
    )

    return connection
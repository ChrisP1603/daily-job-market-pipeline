import os
import getpass

import snowflake.connector
from dotenv import load_dotenv


load_dotenv()


def get_snowflake_connection():

    private_key_path = os.path.join(
        os.environ["LOCALAPPDATA"],
        "SnowflakeKeys",
        "job_market_private.p8"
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
        schema=os.environ["SNOWFLAKE_SCHEMA"]
    )

    return connection
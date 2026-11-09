import os
import getpass
import snowflake.connector

private_key_path = os.path.join(
    os.environ["LOCALAPPDATA"],
    "SnowflakeKeys",
    "job_market_private.p8"
)

passphrase = getpass.getpass("Enter private key passphrase: ")

connection = snowflake.connector.connect(
    account="IDNNKKN-CH78011",
    user="JOB_MARKET_SERVICE",
    authenticator="SNOWFLAKE_JWT",
    private_key_file=private_key_path,
    private_key_password=passphrase,
    role="JOB_MARKET_LOADER_ROLE",
    warehouse="JOB_MARKET_WH",
    database="JOB_MARKET_DB",
    schema="RAW"
)

try:
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                CURRENT_USER(),
                CURRENT_ROLE(),
                CURRENT_WAREHOUSE()
        """)

        print("Connection successful!")
        print(cursor.fetchone())

    finally:
        cursor.close()

finally:
    connection.close()
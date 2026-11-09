import json
from pathlib import Path

from src.utils.snowflake_connection import get_snowflake_connection


def load_jobs_to_snowflake(file_path):

    file_path = Path(file_path)

    with file_path.open("r", encoding="utf-8") as file:
        jobs = json.load(file)

    if not isinstance(jobs, list):
        raise ValueError("Expected a list of jobs")

    # Validate records before connecting
    for job in jobs:
        if not isinstance(job, dict) or not job.get("guid"):
            raise ValueError("Every job must have a valid guid")

    batch_id = file_path.stem
    source = "himalayas"

    if not jobs:
        return 0

    connection = get_snowflake_connection()

    cursor = connection.cursor()

    try:
        # Check whether this batch has already been loaded
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM JOB_MARKET_DB.RAW.JOB_POSTINGS
            WHERE BATCH_ID = %s
            AND SOURCE = %s
            """,
            (batch_id, source)
        )

        existing_count = cursor.fetchone()[0]

        if existing_count == len(jobs):
            print(f"Batch {batch_id} already loaded. Skipping.")
            return 0

        if existing_count > 0:
            raise ValueError(
                f"Batch {batch_id} is partially loaded "
                f"({existing_count}/{len(jobs)} records)."
            )
        
        for job in jobs:

            cursor.execute(
                """
                INSERT INTO JOB_MARKET_DB.RAW.JOB_POSTINGS
                    (JOB_GUID, SOURCE, BATCH_ID, RAW_DATA)
                SELECT
                    %s,
                    %s,
                    %s,
                    PARSE_JSON(%s)
                """,
                (
                    job["guid"],
                    source,
                    batch_id,
                    json.dumps(job, ensure_ascii=False)
                )
            )

        connection.commit()

        return len(jobs)

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
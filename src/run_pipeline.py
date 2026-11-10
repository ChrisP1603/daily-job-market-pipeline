import logging

from src.extract.himalayas_extractor import fetch_all_jobs
from src.utils.raw_storage import save_raw_jobs
from src.load.snowflake_loader import load_jobs_to_snowflake
from src.utils.logger import setup_logger


# Configure application logger
logger = setup_logger(__name__)

# Reduce unnecessary third-party logging
logging.getLogger("snowflake").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("requests").setLevel(logging.WARNING)


def run_pipeline():

    logger.info("Starting Daily Job Market Pipeline")

    # STEP 1: Extract jobs from Himalayas API
    logger.info("Starting extraction")

    jobs = fetch_all_jobs(
        max_pages=3,
        limit=20
    )

    logger.info("Extracted %s jobs", len(jobs))

    if not jobs:
        logger.warning("No jobs extracted. Pipeline stopped.")
        return

    # STEP 2: Save raw jobs locally
    logger.info("Saving raw JSON data")

    file_path = save_raw_jobs(jobs)

    logger.info("Raw data saved to %s", file_path)

    # STEP 3: Load jobs into Snowflake
    logger.info("Starting Snowflake loading")

    loaded_count = load_jobs_to_snowflake(file_path)

    logger.info("Loaded %s jobs into Snowflake", loaded_count)

    logger.info("Daily Job Market Pipeline completed successfully")


if __name__ == "__main__":
    run_pipeline()
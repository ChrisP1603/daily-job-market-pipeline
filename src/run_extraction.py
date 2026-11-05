from src.extract.himalayas_extractor import fetch_all_jobs
from src.utils.raw_storage import save_raw_jobs
from src.utils.logger import setup_logger


logger = setup_logger(__name__)


def main():

    logger.info("Starting Himalayas extraction")

    try:
        jobs = fetch_all_jobs(
            max_pages=3,
            limit=20
        )

        if not jobs:
            logger.warning("No jobs were retrieved")
            return

        output_path = save_raw_jobs(jobs)

        logger.info(
            "Extraction completed successfully. Total jobs: %s",
            len(jobs)
        )

        logger.info(
            "Output file: %s",
            output_path
        )

    except Exception:
        logger.exception("Extraction pipeline failed")
        raise


if __name__ == "__main__":
    main()
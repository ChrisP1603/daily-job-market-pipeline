import json
from pathlib import Path
from datetime import datetime, timezone
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

def save_raw_jobs(jobs):
    """
    Save extracted jobs to a timestamped JSON file.

    Args:
        jobs (list): Raw job dictionaries.

    Returns:
        Path: Location of the saved file.
    """

    project_root = Path(__file__).resolve().parents[2]

    output_dir = project_root / "data" / "raw"

    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_path = output_dir / f"jobs_{timestamp}.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            jobs,
            file,
            ensure_ascii=False,
            indent=2
        )

    logger.info(
        "Saved %s jobs to %s",
        len(jobs),
        output_path
    )

    return output_path
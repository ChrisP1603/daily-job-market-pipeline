import requests

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

BASE_URL = "https://himalayas.app/jobs/api"

def create_session():
    """
    Create an HTTP session with retry logic.
    """

    retry_strategy = Retry(
        total=3,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True
    )

    adapter = HTTPAdapter(
        max_retries=retry_strategy
    )

    session = requests.Session()

    session.mount("https://", adapter)

    return session

def fetch_jobs_page(limit=20, cursor=None):
    """
    Fetch one page of jobs from the Himalayas API.
    """

    params = {"limit": limit}

    if cursor:
        params["cursor"] = cursor

    with create_session() as session:

        response = session.get(
            BASE_URL,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        return response.json()

def fetch_all_jobs(max_pages=3, limit=20):
    """
    Fetch jobs from multiple API pages using cursor pagination.

    Args:
        max_pages (int): Maximum number of pages to fetch.
        limit (int): Jobs requested per page.

    Returns:
        list: Collected job dictionaries.
    """

    all_jobs = []
    cursor = None
    seen_guids = set()

    for page in range(max_pages):

        data = fetch_jobs_page(
            limit=limit,
            cursor=cursor
        )

        jobs = data["jobs"]

        for job in jobs:
            guid = job["guid"]

            if guid not in seen_guids:
                all_jobs.append(job)
                seen_guids.add(guid)

        logger.info(
            "Page %s: %s jobs received",
            page + 1,
            len(jobs)
        )

        cursor = data.get("nextCursor")

        if not cursor or not jobs:
            break

    return all_jobs
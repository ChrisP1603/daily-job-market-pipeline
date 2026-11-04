import requests

BASE_URL = "https://himalayas.app/jobs/api"


def fetch_jobs_page(limit=20, cursor=None):
    """
    Fetch one page of jobs from the Himalayas API.

    Args:
        limit (int): Number of jobs to retrieve.
        cursor (str | None): Cursor for pagination.

    Returns:
        dict: API response containing jobs and pagination metadata.
    """

    params = {
        "limit": limit
    }

    if cursor:
        params["cursor"] = cursor

    response = requests.get(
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

        print(
            f"Page {page + 1}: "
            f"{len(jobs)} jobs received"
        )

        cursor = data.get("nextCursor")

        if not cursor or not jobs:
            break

    return all_jobs
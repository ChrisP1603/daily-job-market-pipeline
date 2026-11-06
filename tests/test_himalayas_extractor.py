from unittest.mock import MagicMock

from src.extract import himalayas_extractor

import pytest
import requests


def test_fetch_jobs_page(monkeypatch):

    # 1. Create fake API response
    fake_data = {
        "jobs": [
            {
                "guid": "job-001",
                "title": "Data Engineer",
                "companyName": "Test Company"
            }
        ],
        "nextCursor": "cursor-123"
    }

    # 2. Mock HTTP response
    mock_response = MagicMock()
    mock_response.json.return_value = fake_data

    # 3. Mock requests session
    mock_session = MagicMock()
    mock_session.get.return_value = mock_response

    # 4. Replace real session with mock
    mock_context = MagicMock()
    mock_context.__enter__.return_value = mock_session

    monkeypatch.setattr(
        himalayas_extractor,
        "create_session",
        lambda: mock_context
    )

    # 5. Execute function
    result = himalayas_extractor.fetch_jobs_page(limit=5)

    # 6. Verify results
    assert len(result["jobs"]) == 1

    assert result["jobs"][0]["title"] == "Data Engineer"

    assert result["nextCursor"] == "cursor-123"

    # 7. Verify request parameters
    mock_session.get.assert_called_once_with(
        himalayas_extractor.BASE_URL,
        params={"limit": 5},
        timeout=30
    )

def test_fetch_all_jobs_pagination_and_deduplication(monkeypatch):

    # Fake API responses
    fake_pages = [
        {
            "jobs": [
                {"guid": "job-001", "title": "Data Engineer"},
                {"guid": "job-002", "title": "Data Analyst"}
            ],
            "nextCursor": "cursor-page-2"
        },
        {
            "jobs": [
                {"guid": "job-002", "title": "Data Analyst"},
                {"guid": "job-003", "title": "Python Developer"}
            ],
            "nextCursor": None
        }
    ]

    calls = []

    def mock_fetch_jobs_page(limit=20, cursor=None):

        calls.append({
            "limit": limit,
            "cursor": cursor
        })

        return fake_pages[len(calls) - 1]

    # Replace real API function
    monkeypatch.setattr(
        himalayas_extractor,
        "fetch_jobs_page",
        mock_fetch_jobs_page
    )

    # Execute extraction
    jobs = himalayas_extractor.fetch_all_jobs(
        max_pages=5,
        limit=2
    )

    # Verify deduplication
    assert len(jobs) == 3

    assert [job["guid"] for job in jobs] == [
        "job-001",
        "job-002",
        "job-003"
    ]

    # Verify cursor pagination
    assert calls == [
        {"limit": 2, "cursor": None},
        {"limit": 2, "cursor": "cursor-page-2"}
    ]

def test_fetch_jobs_page_http_error(monkeypatch):

    # Simulate failed HTTP response
    mock_response = MagicMock()

    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError(
            "500 Server Error"
        )
    )

    # Mock HTTP session
    mock_session = MagicMock()
    mock_session.get.return_value = mock_response

    mock_context = MagicMock()
    mock_context.__enter__.return_value = mock_session

    monkeypatch.setattr(
        himalayas_extractor,
        "create_session",
        lambda: mock_context
    )

    # Verify that the function raises HTTPError
    with pytest.raises(requests.exceptions.HTTPError):

        himalayas_extractor.fetch_jobs_page(
            limit=5
        )

    # Verify request was made
    mock_session.get.assert_called_once()

def test_retry_configuration():

    session = himalayas_extractor.create_session()

    try:
        adapter = session.get_adapter("https://")

        retry = adapter.max_retries

        # Maximum retries
        assert retry.total == 3

        # Exponential backoff
        assert retry.backoff_factor == 2

        # Retriable HTTP status codes
        assert set(retry.status_forcelist) == {
            429, 500, 502, 503, 504
        }

        # Retry only GET requests
        assert set(retry.allowed_methods) == {"GET"}

        # Respect server Retry-After header
        assert retry.respect_retry_after_header is True

    finally:
        session.close()
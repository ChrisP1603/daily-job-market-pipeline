import json
from unittest.mock import MagicMock
import pytest
from src.load import snowflake_loader


# ============================================================
# TEST 1: Skip an already loaded batch (Idempotency)
# ============================================================

def test_skip_existing_batch(tmp_path, monkeypatch):

    # Create temporary JSON file
    jobs = [
        {"guid": "job-001", "title": "Data Engineer"},
        {"guid": "job-002", "title": "Data Analyst"}
    ]

    file_path = tmp_path / "jobs_test.json"

    file_path.write_text(
        json.dumps(jobs),
        encoding="utf-8"
    )

    # Mock Snowflake connection
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value = mock_cursor

    # Simulate an already-loaded batch with 2 jobs
    mock_cursor.fetchone.return_value = (2,)

    monkeypatch.setattr(
        snowflake_loader,
        "get_snowflake_connection",
        lambda: mock_connection
    )

    # Execute loader
    result = snowflake_loader.load_jobs_to_snowflake(file_path)

    # Verify that no jobs were inserted
    assert result == 0

    # Only SELECT should execute, not INSERT
    assert mock_cursor.execute.call_count == 1

    assert "SELECT COUNT(*)" in (
        mock_cursor.execute.call_args.args[0]
    )

    # No commit required
    mock_connection.commit.assert_not_called()

    # Verify resources closed
    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()


# ============================================================
# TEST 2: Successfully load new jobs
# ============================================================

def test_load_new_jobs(tmp_path, monkeypatch):

    # Create temporary JSON file
    jobs = [
        {"guid": "job-001", "title": "Data Engineer"},
        {"guid": "job-002", "title": "Data Analyst"}
    ]

    file_path = tmp_path / "jobs_test.json"

    file_path.write_text(
        json.dumps(jobs),
        encoding="utf-8"
    )

    # Mock Snowflake connection
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value = mock_cursor

    # Simulate an empty batch in Snowflake
    mock_cursor.fetchone.return_value = (0,)

    monkeypatch.setattr(
        snowflake_loader,
        "get_snowflake_connection",
        lambda: mock_connection
    )

    # Execute loader
    result = snowflake_loader.load_jobs_to_snowflake(file_path)

    # Verify number of loaded jobs
    assert result == 2

    # 1 SELECT + 2 INSERT statements
    assert mock_cursor.execute.call_count == 3

    # Verify INSERT statements
    insert_calls = mock_cursor.execute.call_args_list[1:]

    for call in insert_calls:
        assert "INSERT INTO" in call.args[0]
        assert "PARSE_JSON" in call.args[0]

    # Verify correct job GUIDs were inserted
    first_insert = insert_calls[0].args[1]
    second_insert = insert_calls[1].args[1]

    assert first_insert[0] == "job-001"
    assert second_insert[0] == "job-002"

    # Verify source
    assert first_insert[1] == "himalayas"
    assert second_insert[1] == "himalayas"

    # Verify batch ID
    assert first_insert[2] == "jobs_test"
    assert second_insert[2] == "jobs_test"

    # Verify transaction committed
    mock_connection.commit.assert_called_once()

    # No rollback on success
    mock_connection.rollback.assert_not_called()

    # Verify resources closed
    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()

# ============================================================
# TEST 3: Rollback when an INSERT fails
# ============================================================

def test_rollback_on_insert_failure(tmp_path, monkeypatch):

    # Create temporary JSON file
    jobs = [
        {"guid": "job-001", "title": "Data Engineer"},
        {"guid": "job-002", "title": "Data Analyst"}
    ]

    file_path = tmp_path / "jobs_test.json"

    file_path.write_text(
        json.dumps(jobs),
        encoding="utf-8"
    )

    # Mock Snowflake connection
    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value = mock_cursor

    # SELECT succeeds, first INSERT succeeds,
    # second INSERT raises an exception
    mock_cursor.execute.side_effect = [
        None,
        None,
        Exception("Simulated Snowflake INSERT failure")
    ]

    mock_cursor.fetchone.return_value = (0,)

    monkeypatch.setattr(
        snowflake_loader,
        "get_snowflake_connection",
        lambda: mock_connection
    )

    # Verify that the loader raises the exception
    with pytest.raises(
        Exception,
        match="Simulated Snowflake INSERT failure"
    ):
        snowflake_loader.load_jobs_to_snowflake(file_path)

    # Verify that rollback was executed
    mock_connection.rollback.assert_called_once()

    # Verify that commit was NOT executed
    mock_connection.commit.assert_not_called()

    # Verify resources were closed
    mock_cursor.close.assert_called_once()
    mock_connection.close.assert_called_once()
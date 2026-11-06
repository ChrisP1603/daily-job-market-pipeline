import json

from src.utils import raw_storage


def test_save_raw_jobs(tmp_path, monkeypatch):

    # 1. Create sample jobs
    fake_jobs = [
        {
            "guid": "job-001",
            "title": "Data Engineer",
            "companyName": "Test Company"
        },
        {
            "guid": "job-002",
            "title": "Data Analyst",
            "companyName": "Another Company"
        }
    ]

    # 2. Redirect storage to temporary directory
    fake_module_path = (
        tmp_path / "src" / "utils" / "raw_storage.py"
    )

    monkeypatch.setattr(
        raw_storage,
        "__file__",
        str(fake_module_path)
    )

    # 3. Execute storage function
    output_path = raw_storage.save_raw_jobs(fake_jobs)

    # 4. Verify file exists
    assert output_path.exists()

    # 5. Verify correct directory
    assert output_path.parent == tmp_path / "data" / "raw"

    # 6. Verify JSON contents
    with open(output_path, "r", encoding="utf-8") as file:
        saved_jobs = json.load(file)

    assert saved_jobs == fake_jobs
    assert len(saved_jobs) == 2
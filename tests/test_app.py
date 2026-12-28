"""Three test cases. Each uses its own temporary data directory."""
import pytest

from app import create_app

VALID = {
    "student_name": "Test Student",
    "registration_number": "SP00-BCS-000",
    "assignment_title": "Test Assignment",
    "submission_url": "https://github.com/example/repo",
}


@pytest.fixture
def client(tmp_path):
    return create_app(data_dir=str(tmp_path)).test_client()


def test_valid_submission_is_saved_and_listed(client):
    response = client.post("/", data=VALID, follow_redirects=True)
    assert response.status_code == 200
    assert b"Test Assignment" in response.data


def test_empty_registration_number_is_rejected(client):
    response = client.post("/", data={**VALID, "registration_number": ""})
    assert response.status_code == 400
    assert b"Registration number is required." in response.data
    assert b"Saved Submissions (0)" in response.data


def test_invalid_url_is_rejected(client):
    response = client.post("/", data={**VALID, "submission_url": "not-a-link"})
    assert response.status_code == 400
    assert b"valid http or https" in response.data
    assert b"Saved Submissions (0)" in response.data

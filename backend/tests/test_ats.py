"""
ATS endpoint tests for CargoZen.
Mocks the database access layer so route behavior can be verified without a live database.
"""

from unittest.mock import patch
from fastapi.testclient import TestClient
from app.core.security import create_access_token
from app.main import app

client = TestClient(app)

USER_ROW = {
    "user_id": 1,
    "username": "admin",
    "email": "admin@cargozen.com",
    "full_name": "System Administrator",
    "role_id": 1,
    "role_name": "ADMIN",
    "is_active": True,
}


def auth_headers() -> dict:
    token = create_access_token({"sub": "1"})
    return {"Authorization": f"Bearer {token}"}


def _db_user_query(sql, params=None, schema=None):
    if "FROM users" in sql or "FROM users u" in sql:
        return USER_ROW
    return None


class TestATSEndpoints:
    def test_create_job_success(self):
        payload = {
            "job_code": "JOB-001",
            "title": "Logistics Specialist",
            "department": "Operations",
            "location": "Dubai",
            "description": "Manage candidate workflow.",
            "employment_type": "Full-Time",
            "posted_date": "2026-06-01",
            "closing_date": "2026-06-30",
            "status": "OPEN",
        }

        with patch("app.api.deps.execute_one", side_effect=_db_user_query), \
             patch("app.api.security.execute_one", return_value={"exists": 1}), \
             patch("app.api.routes.ats.execute_one", return_value={"job_id": 1}):
            response = client.post("/api/ats/jobs", json=payload, headers=auth_headers())

        assert response.status_code == 201
        assert response.json()["message"] == "Job created"

    def test_list_candidates_returns_paged_data(self):
        rows = [
            {
                "candidate_id": 1,
                "org_id": 1,
                "first_name": "Jane",
                "last_name": "Doe",
                "email": "jane.doe@example.com",
                "phone": "1234567890",
                "resume_url": "https://example.com/resume.pdf",
                "profile": {"skills": ["logistics"]},
                "status": "APPLIED",
                "created_at": "2026-06-01T10:00:00",
                "updated_at": "2026-06-01T10:00:00",
            }
        ]

        with patch("app.api.deps.execute_one", side_effect=_db_user_query), \
             patch("app.api.security.execute_one", return_value={"exists": 1}), \
             patch("app.api.routes.ats.execute_one", return_value={"cnt": 1}), \
             patch("app.api.routes.ats.execute_query", return_value=rows):
            response = client.get("/api/ats/candidates", headers=auth_headers())

        assert response.status_code == 200
        payload = response.json()
        assert payload["total"] == 1
        assert payload["data"][0]["email"] == "jane.doe@example.com"

    def test_get_candidate_not_found_returns_404(self):
        with patch("app.api.deps.execute_one", side_effect=_db_user_query), \
             patch("app.api.security.execute_one", return_value={"exists": 1}), \
             patch("app.api.routes.ats.execute_one", return_value=None):
            response = client.get("/api/ats/candidates/999", headers=auth_headers())

        assert response.status_code == 404
        assert response.json()["detail"] == "Candidate not found"

    def test_ats_permission_denied(self):
        with patch("app.api.deps.execute_one", side_effect=_db_user_query), \
             patch("app.api.security.execute_one", return_value=None):
            response = client.get("/api/ats/jobs", headers=auth_headers())

        assert response.status_code == 403
        assert response.json()["detail"] == "Forbidden"

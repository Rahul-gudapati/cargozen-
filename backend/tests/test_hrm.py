"""
HRM endpoint tests for CargoZen.
Mocks the database layer and permission checks so HRM routes can be verified without a live database.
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


def _deps_execute_one(sql, params=None, schema=None):
    if "FROM users" in sql:
        return USER_ROW
    if "FROM token_blacklist" in sql:
        return None
    return None


class TestHRMEndpoints:
    def test_list_employees_returns_paged_data(self):
        rows = [
            {
                "employee_id": 1,
                "employee_code": "EMP001",
                "first_name": "Jane",
                "last_name": "Doe",
                "email": "jane.doe@example.com",
                "department": "HR",
                "role": "Manager",
                "manager_name": "John Smith",
                "is_active": True,
            }
        ]

        with patch("app.api.deps.execute_one", side_effect=_deps_execute_one), \
             patch("app.api.routes.hrm.execute_one", return_value={"cnt": 1}), \
             patch("app.api.routes.hrm.execute_query", return_value=rows):
            response = client.get("/api/hr/employees", headers=auth_headers())

        assert response.status_code == 200
        payload = response.json()
        assert payload["total"] == 1
        assert payload["data"][0]["email"] == "jane.doe@example.com"

    def test_get_employee_not_found_returns_404(self):
        with patch("app.api.deps.execute_one", side_effect=_deps_execute_one), \
             patch("app.api.routes.hrm.execute_one", return_value=None):
            response = client.get("/api/hr/employees/999", headers=auth_headers())

        assert response.status_code == 404
        assert response.json()["detail"] == "Employee not found"

    def test_create_employee_success(self):
        payload = {
            "employee_code": "EMP002",
            "first_name": "Alice",
            "last_name": "Smith",
            "email": "alice.smith@example.com",
            "phone": "1234567890",
            "department": "Finance",
            "role": "Analyst",
            "manager_id": 1,
            "date_of_joining": "2026-06-01",
            "status": "ACTIVE",
            "is_active": True,
        }

        with patch("app.api.deps.execute_one", side_effect=_deps_execute_one), \
             patch("app.api.routes.hrm.execute_one", return_value={"employee_id": 2}):
            response = client.post("/api/hr/employees", json=payload, headers=auth_headers())

        assert response.status_code == 201
        assert response.json()["message"] == "Employee created successfully"

    def test_create_absence_with_permission(self):
        payload = {
            "employee_id": 1,
            "leave_type": "SICK",
            "start_date": "2026-06-15",
            "end_date": "2026-06-16",
            "status": "PENDING",
            "reason": "Fever",
        }

        with patch("app.api.deps.execute_one", side_effect=_deps_execute_one), \
             patch("app.api.security.execute_one", return_value={"exists": 1}), \
             patch("app.api.routes.hrm.execute_one", return_value={"absence_id": 1}):
            response = client.post("/api/hr/absence-management", json=payload, headers=auth_headers())

        assert response.status_code == 201
        assert response.json()["message"] == "Absence request created successfully"

    def test_get_asset_not_found_returns_404(self):
        with patch("app.api.deps.execute_one", side_effect=_deps_execute_one), \
             patch("app.api.routes.hrm.execute_one", return_value=None):
            response = client.get("/api/hr/assets/999", headers=auth_headers())

        assert response.status_code == 404
        assert response.json()["detail"] == "Asset not found"

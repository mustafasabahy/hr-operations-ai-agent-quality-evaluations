from fastapi.testclient import TestClient

from api.app import create_app


def employee_payload(email: str = "ada@example.com") -> dict:
    return {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": email,
        "job_title": "Engineer",
    }


def test_employee_crud(tmp_path) -> None:
    with TestClient(create_app(tmp_path / "hr.db")) as client:
        created = client.post("/employees", json=employee_payload())
        assert created.status_code == 201
        employee_id = created.json()["id"]

        assert client.get(f"/employees/{employee_id}").json()["email"] == "ada@example.com"
        assert len(client.get("/employees", params={"query": "love"}).json()) == 1
        updated = client.patch(f"/employees/{employee_id}", json={"job_title": "Lead Engineer"})
        assert updated.json()["job_title"] == "Lead Engineer"
        assert client.delete(f"/employees/{employee_id}").status_code == 204
        assert client.get(f"/employees/{employee_id}").status_code == 404


def test_vacation_lifecycle_updates_balance(tmp_path) -> None:
    with TestClient(create_app(tmp_path / "hr.db")) as client:
        employee_id = client.post("/employees", json=employee_payload()).json()["id"]
        balance = client.post(
            f"/employees/{employee_id}/vacation-adjustments", json={"days": 20, "reason": "annual grant"}
        )
        assert balance.json()["available_days"] == 20

        request = client.post(
            "/vacation-requests",
            json={
                "employee_id": employee_id,
                "start_date": "2027-01-10",
                "end_date": "2027-01-14",
                "reason": "trip",
            },
        )
        assert request.status_code == 201
        request_id = request.json()["id"]
        assert request.json()["days"] == 5

        assert client.post(f"/vacation-requests/{request_id}/approve").json()["status"] == "approved"
        assert client.get(f"/employees/{employee_id}/vacation-balance").json()["available_days"] == 15
        assert client.post(f"/vacation-requests/{request_id}/cancel").json()["status"] == "cancelled"
        assert client.get(f"/employees/{employee_id}/vacation-balance").json()["available_days"] == 20


def test_vacation_rules_are_enforced(tmp_path) -> None:
    with TestClient(create_app(tmp_path / "hr.db")) as client:
        employee_id = client.post("/employees", json=employee_payload()).json()["id"]
        payload = {
            "employee_id": employee_id,
            "start_date": "2027-02-01",
            "end_date": "2027-02-03",
        }
        request_id = client.post("/vacation-requests", json=payload).json()["id"]
        assert client.post("/vacation-requests", json=payload).status_code == 409
        assert client.post(f"/vacation-requests/{request_id}/approve").status_code == 400
        assert client.delete(f"/employees/{employee_id}").status_code == 409

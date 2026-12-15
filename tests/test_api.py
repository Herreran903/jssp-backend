"""Tests for the HTTP responses in app/main.py. They do not run MiniZinc."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app

client = TestClient(create_app())


def make_config(**changes: object) -> dict[str, object]:
    """Return a valid solver configuration. Use changes to replace some fields."""
    fields: dict[str, object] = {
        "problemType": "jssp_maint",
        "solver": "gecode",
        "searchHeuristic": "first_fail",
        "valueChoice": "indomain_min",
        "timeLimitSec": 10,
        "maxSolutions": 1,
    }
    return fields | changes


def test_health_check_answers_ok() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "JSSP Backend"}


def test_solve_needs_an_instance_id() -> None:
    response = client.post("/api/solve-once", json={"solverConfig": make_config()})
    assert response.status_code == 400
    assert response.json() == {"detail": "Field 'instanceId' is required"}


def test_solve_rejects_an_unknown_solver() -> None:
    body = {"instanceId": "sample-maint", "solverConfig": make_config(solver="magic")}
    response = client.post("/api/solve-once", json=body)
    assert response.status_code == 400
    assert "Invalid solverConfig" in response.json()["detail"]


def test_solve_rejects_an_instance_that_does_not_exist() -> None:
    body = {"instanceId": "missing", "solverConfig": make_config()}
    response = client.post("/api/solve-once", json=body)
    assert response.status_code == 400
    assert response.json() == {"detail": "Instance not found: missing"}

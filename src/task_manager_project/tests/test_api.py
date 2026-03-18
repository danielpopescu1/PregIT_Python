import pytest
from fastapi.testclient import TestClient
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_task():
    payload = {
        "title": "API test",
        "owner": "Developer",
        "description": "FastAPI test"
    }
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "API test"
    assert data["status"] == "CREATED"
    assert "id" in data


def test_get_invalid_task():
    response = client.get("/tasks/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_workflow_transition_valid():
    create_res = client.post("/tasks", json={"title": "Test", "owner": "User"})
    task_id = create_res.json()["id"]

    response = client.post(f"/tasks/{task_id}/status", json={"new_status": "IN_PROGRESS"})
    assert response.status_code == 200
    assert response.json()["status"] == "IN_PROGRESS"


def test_workflow_transition_invalid():
    create_res = client.post("/tasks", json={"title": "Test", "owner": "User"})
    task_id = create_res.json()["id"]

    response = client.post(f"/tasks/{task_id}/status", json={"new_status": "DONE"})
    assert response.status_code == 409
    assert "Cannot transition" in response.json()["detail"]
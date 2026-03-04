import pytest
from fastapi.testclient import TestClient
from src.app import app

@pytest.fixture
def client():
    """Provide a test client for the FastAPI app"""
    return TestClient(app)

@pytest.fixture
def sample_activities(client):
    """Fetch activities and return for testing"""
    response = client.get("/activities")
    return response.json()

"""
Basic smoke tests. Run with: pytest
Note: /support/query requires OPENAI_API_KEY to fully succeed since agents
call the LLM; /health does not.
"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["orchestration"] == "LangGraph"


def test_support_query_requires_message():
    response = client.post("/support/query", json={"customer_id": "CUST-1001", "message": ""})
    assert response.status_code == 422  # min_length validation


def test_support_query_missing_customer_id():
    response = client.post("/support/query", json={"message": "Hello"})
    assert response.status_code == 422

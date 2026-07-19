from uuid import UUID

import pytest
from httpx import AsyncClient


@pytest.mark.anyio
async def test_health_returns_typed_success_response(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["data"] == {
        "status": "healthy",
        "application": "TenderFusion API",
        "version": "0.2.0",
    }
    assert payload["error"] is None
    assert UUID(payload["request_id"])
    assert response.headers["X-Request-ID"] == payload["request_id"]


@pytest.mark.anyio
async def test_health_reuses_safe_request_id(client: AsyncClient) -> None:
    response = await client.get(
        "/api/v1/health",
        headers={"X-Request-ID": "manual-test-001"},
    )

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "manual-test-001"
    assert response.json()["request_id"] == "manual-test-001"


@pytest.mark.anyio
async def test_health_replaces_unsafe_request_id(client: AsyncClient) -> None:
    response = await client.get(
        "/api/v1/health",
        headers={"X-Request-ID": "contains spaces"},
    )

    generated_request_id = response.json()["request_id"]
    assert response.status_code == 200
    assert generated_request_id != "contains spaces"
    assert UUID(generated_request_id)
    assert response.headers["X-Request-ID"] == generated_request_id


@pytest.mark.anyio
async def test_health_is_documented_in_openapi(client: AsyncClient) -> None:
    response = await client.get("/openapi.json")

    assert response.status_code == 200
    assert "/api/v1/health" in response.json()["paths"]

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import create_app


@pytest.mark.anyio
async def test_not_found_uses_unified_error_response(client: AsyncClient) -> None:
    response = await client.get(
        "/api/v1/not-found",
        headers={"X-Request-ID": "manual-test-404"},
    )

    assert response.status_code == 404
    assert response.headers["X-Request-ID"] == "manual-test-404"
    assert response.json() == {
        "success": False,
        "data": None,
        "error": {
            "code": "NOT_FOUND",
            "message": "请求的资源不存在",
            "details": None,
        },
        "request_id": "manual-test-404",
    }


@pytest.mark.anyio
async def test_validation_error_uses_unified_error_response() -> None:
    application = create_app()

    @application.get("/__test__/validation")
    async def validation_probe(limit: int) -> dict[str, int]:
        return {"limit": limit}

    transport = ASGITransport(app=application)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/__test__/validation?limit=invalid")

    payload = response.json()
    assert response.status_code == 422
    assert payload["success"] is False
    assert payload["data"] is None
    assert payload["error"]["code"] == "VALIDATION_ERROR"
    assert payload["error"]["details"]["errors"][0]["location"] == [
        "query",
        "limit",
    ]
    assert response.headers["X-Request-ID"] == payload["request_id"]


@pytest.mark.anyio
async def test_unexpected_error_hides_internal_details() -> None:
    application = create_app()

    @application.get("/__test__/unexpected")
    async def unexpected_probe() -> None:
        raise RuntimeError("sensitive internal detail")

    transport = ASGITransport(app=application, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/__test__/unexpected",
            headers={"X-Request-ID": "manual-test-500"},
        )

    payload = response.json()
    assert response.status_code == 500
    assert response.headers["X-Request-ID"] == "manual-test-500"
    assert payload["error"] == {
        "code": "INTERNAL_SERVER_ERROR",
        "message": "服务器内部错误",
        "details": None,
    }
    assert "sensitive internal detail" not in response.text

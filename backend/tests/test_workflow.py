import pytest
from httpx import AsyncClient

from app.services.executions import wait_for_execution


@pytest.mark.anyio
async def test_query_execution_document_and_subscription_increment(client: AsyncClient) -> None:
    parsed_response = await client.post(
        "/api/v1/intents/parse",
        json={
            "original_query": "最近1个月安徽省服务器招标信息，金额50万元以上，排除维保项目",
            "reference_time": "2026-07-19T12:00:00+08:00",
            "timezone": "Asia/Shanghai",
        },
    )
    assert parsed_response.status_code == 200
    parsed = parsed_response.json()["data"]
    assert parsed["intent"]["region"] == "安徽"
    assert parsed["intent"]["keywords"] == ["服务器"]
    assert parsed["intent"]["min_amount"] == 500_000
    assert parsed["intent"]["exclude_keywords"] == ["维保项目"]

    created_response = await client.post(
        "/api/v1/executions",
        json={
            "parse_id": parsed["parse_id"],
            "original_query": parsed["intent"]["original_query"],
            "intent": parsed["intent"],
        },
    )
    assert created_response.status_code == 202
    execution_id = created_response.json()["data"]["id"]
    await wait_for_execution(execution_id)

    execution = (await client.get(f"/api/v1/executions/{execution_id}")).json()["data"]
    assert execution["status"] == "succeeded"
    assert execution["statistics"]["discovered_count"] == 4
    assert execution["statistics"]["final_count"] == 3

    items = (await client.get(f"/api/v1/executions/{execution_id}/items")).json()["data"]
    assert items["total"] == 3
    assert all(item["amount"] >= 500_000 for item in items["items"])

    first_page_response = await client.get(
        f"/api/v1/executions/{execution_id}/items", params={"page": 1, "page_size": 2}
    )
    first_page = first_page_response.json()["data"]
    assert first_page["total"] == 3
    assert len(first_page["items"]) == 2
    second_page = (
        await client.get(
            f"/api/v1/executions/{execution_id}/items", params={"page": 2, "page_size": 2}
        )
    ).json()["data"]
    assert len(second_page["items"]) == 1
    assert (
        await client.get(f"/api/v1/executions/{execution_id}/items", params={"page": 0})
    ).status_code == 422

    documents = (await client.get(f"/api/v1/executions/{execution_id}/documents")).json()["data"]
    assert len(documents) == 1
    download = await client.get(f"/api/v1/documents/{documents[0]['id']}/download")
    assert download.status_code == 200
    assert download.content.startswith(b"PK")

    subscription_intent = dict(parsed["intent"])
    subscription_intent.update(
        {
            "execution_type": "scheduled",
            "schedule_type": "daily",
            "schedule_time": "09:00",
        }
    )
    subscription_response = await client.post(
        "/api/v1/subscriptions",
        json={
            "original_query": "最近1个月安徽省服务器招标信息，每天9:00汇总",
            "parsed_intent": subscription_intent,
        },
    )
    assert subscription_response.status_code == 201
    subscription_id = subscription_response.json()["data"]["id"]

    first_run = await client.post(f"/api/v1/subscriptions/{subscription_id}/run-now")
    first_execution_id = first_run.json()["data"]["id"]
    await wait_for_execution(first_execution_id)
    first_result = (await client.get(f"/api/v1/executions/{first_execution_id}/items")).json()[
        "data"
    ]
    assert first_result["total"] == 3

    second_run = await client.post(f"/api/v1/subscriptions/{subscription_id}/run-now")
    second_execution_id = second_run.json()["data"]["id"]
    await wait_for_execution(second_execution_id)
    second_result = (await client.get(f"/api/v1/executions/{second_execution_id}/items")).json()[
        "data"
    ]
    assert second_result["total"] == 0

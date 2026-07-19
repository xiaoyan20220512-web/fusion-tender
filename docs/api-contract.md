# API 契约（v0.2）

API 前缀为 `/api/v1`。除文件下载和 204 响应外，接口使用统一结构：

```json
{
  "success": true,
  "data": {},
  "error": null,
  "request_id": "uuid"
}
```

错误响应的 `error` 包含稳定的 `code`、可读的 `message` 和可选 `details`。每个响应均携带 `X-Request-ID`。

## 意图解析

`POST /intents/parse`

请求包含 `original_query`、可选 `reference_time` 和 `timezone`。响应返回 `parse_id`、结构化 `SearchIntent`、警告、歧义字段和解析参考时间。`SearchIntent` 包含关键词、排除词、地区、日期、金额范围和调度条件。

## 执行任务

- `POST /executions`：创建任务，HTTP 202。
- `GET /executions/{id}`：读取阶段、进度、统计和来源状态。
- `GET /executions/{id}/items?page=1&page_size=20`：分页读取结果。
- `GET /executions/{id}/documents`：读取报告元信息。
- `POST /executions/{id}/retry`：基于意图快照创建新任务，HTTP 202。
- `POST /executions/{id}/cancel`：取消排队或执行中的任务。

执行状态为 `queued`、`running`、`partial_success`、`succeeded`、`failed` 或 `cancelled`。单一来源失败时任务可以 `partial_success` 完成。

## 订阅

- `GET /subscriptions`
- `POST /subscriptions`
- `PATCH /subscriptions/{id}`
- `POST /subscriptions/{id}/pause`
- `POST /subscriptions/{id}/resume`
- `POST /subscriptions/{id}/run-now`
- `DELETE /subscriptions/{id}`

订阅必须使用 `once`、`daily` 或 `weekly` 调度。每个订阅维护独立快照；后续执行只返回新项目或内容哈希发生变化的项目。

## 文档

- `GET /documents/{id}`：文档元信息。
- `GET /documents/{id}/download`：DOCX 文件流。

下载接口不使用 JSON 包装；数据库存在记录但文件丢失时返回 HTTP 410。

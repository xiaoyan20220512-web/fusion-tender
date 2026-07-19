# API 契约（阶段 1）

API 前缀为 `/api/v1`。普通接口返回统一结构：

```json
{
  "success": true,
  "data": {},
  "error": null,
  "request_id": "uuid"
}
```

## 意图解析

- `POST /intents/parse`
- 请求：`{ "original_query": "...", "reference_time": "...", "timezone": "Asia/Shanghai" }`
- 响应：解析后的 `SearchIntent`、警告、歧义字段及是否需要确认。

## 执行

- `POST /executions`
- `GET /executions/{id}`
- `GET /executions/{id}/items`
- `GET /executions/{id}/documents`
- `POST /executions/{id}/retry`
- `POST /executions/{id}/cancel`

创建执行返回 HTTP 202。进度由 `GET /executions/{id}` 中的阶段状态和统计数字驱动。

## 订阅

- `POST /subscriptions`
- `GET /subscriptions`
- `PATCH /subscriptions/{id}`
- `POST /subscriptions/{id}/pause`
- `POST /subscriptions/{id}/resume`
- `POST /subscriptions/{id}/run-now`
- `DELETE /subscriptions/{id}`

## 文档

- `GET /documents/{id}`
- `GET /documents/{id}/download`

下载接口返回 DOCX 文件流，不使用 JSON 包装。阶段 1 Mock 只展示入口并明确提示真实 Word 将在阶段 6 实现。


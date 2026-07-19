# 阶段 1 架构说明

## 边界

阶段 1 只实现前端产品原型、TypeScript 类型、API 客户端、Mock 服务和测试，不包含真实爬虫、后端业务、调度器或 Word 生成。

## 前端数据流

```text
View -> Pinia Store / API Service -> Axios Client -> Mock Adapter 或 FastAPI
```

- 页面只依赖 `src/api/` 暴露的接口函数。
- Mock 通过 `axios-mock-adapter` 挂载到同一个 Axios 实例。
- Mock 执行进度由 Mock 服务根据任务状态计算；页面只轮询接口，不在组件内伪造进度。
- 当 `VITE_USE_MOCK=false` 时，请求直接发送给后端。

## 约定

- JSON 字段使用 `snake_case`，与后续 Pydantic Schema 保持一致。
- 日期使用 `YYYY-MM-DD`，日期时间使用 ISO 8601。
- 星期使用 ISO 编号：1 为周一，7 为周日。
- 默认时区为 `Asia/Shanghai`。
- 相对日期在订阅中保留原始相对规则，每次执行由后端重新解析。


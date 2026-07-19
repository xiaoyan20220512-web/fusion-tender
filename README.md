# TenderFusion

TenderFusion 是面向招投标信息检索、聚合和订阅场景的智能查询系统。

当前已完成阶段 1：Vue 3 前端产品原型。所有演示数据集中在 `frontend/src/mocks/`，不会冒充真实抓取结果。后端、真实数据源、Word 生成和调度能力将在后续阶段实现。

## 启动前端

```bash
cd frontend
npm install
npm run dev
```

默认开发环境启用 Mock。复制 `.env.example` 后，可通过以下变量切换：

```text
VITE_API_BASE_URL=/api/v1
VITE_USE_MOCK=true
```

生产模式禁止启用 Mock；`vite.config.ts` 会在错误配置时中止构建。

## 验证命令

```bash
npm run lint
npm run type-check
npm run test
npm run build
```

## 页面路由

- `/query`：智能查询与解析条件确认
- `/executions/:executionId`：后端状态驱动的执行过程
- `/executions/:executionId/results`：查询统计、公告与报告入口
- `/subscriptions`：订阅创建、暂停、恢复和删除

架构及接口约定见 [`docs/`](docs/)，后端目录职责见
[`docs/backend-structure.md`](docs/backend-structure.md)。

# TenderFusion

TenderFusion 是一套面向招投标信息检索、聚合、筛选与持续订阅场景的智能查询系统。用户可以直接使用自然语言描述采购主题、目标地区、时间范围和执行方式，系统将查询内容解析为结构化条件，从多个招投标信息源采集公告，经过标准化、过滤与去重后统一展示，并支持定时订阅、增量跟踪和 Word 报告生成。

项目旨在把分散、重复且需要人工持续关注的招投标信息处理流程，整合为“描述需求—确认条件—执行检索—查看结果—持续订阅”的完整工作流，帮助用户更高效地发现和整理目标项目。

## 核心能力

- **自然语言查询**：从用户输入中提取关键词、地区、日期范围和执行方式，并允许在执行前确认或修改解析结果。
- **多来源信息聚合**：通过相互隔离的数据源适配器采集招标、采购及相关公告，统一转换为标准数据结构。
- **智能筛选与去重**：按照主题、地区和时间范围过滤结果，并对跨网站重复公告进行识别与合并。
- **任务执行跟踪**：以阶段状态、处理数量和异常信息展示查询任务的实时执行进度，支持取消与失败重试。
- **结果集中管理**：集中查看统计信息、公告列表、公告详情、来源链接及附件信息。
- **定时订阅与增量更新**：保存查询条件，按照指定周期自动运行，支持暂停、恢复、立即执行和删除订阅。
- **报告生成**：将筛选后的公告与执行统计整理为可下载的 Word 报告，便于归档、分享和后续处理。
- **统一 API 契约**：前后端通过版本化 REST API、统一响应结构和 Request ID 保持清晰、可追踪的交互边界。

## 使用流程

```text
自然语言描述需求
        ↓
解析并确认查询条件
        ↓
立即执行检索 / 创建定时订阅
        ↓
多来源采集、清洗、过滤与去重
        ↓
查看统计、公告详情和附件
        ↓
下载 Word 报告 / 持续接收增量结果
```

## 当前实现状态

项目正在按阶段建设，仓库当前包含可运行的 Vue 3 前端产品原型和 FastAPI 后端基础工程。

| 模块 | 状态 | 说明 |
| --- | --- | --- |
| 智能查询与条件确认 | 已完成前端原型 | 支持自然语言输入、结构化条件展示和编辑 |
| 执行进度与结果展示 | 已完成前端原型 | 支持阶段进度、统计、公告详情和报告入口 |
| 订阅管理 | 已完成前端原型 | 支持创建、暂停、恢复、立即运行和删除 |
| Mock API 与演示数据 | 已完成 | 集中位于 `frontend/src/mocks/`，不冒充真实抓取结果 |
| FastAPI 基础工程 | 已完成 | 已实现健康检查、Request ID 和统一错误响应 |
| 真实业务 API 与数据存储 | 规划中 | 将实现查询、执行、订阅、文档及数据库能力 |
| 自然语言解析服务 | 规划中 | 将结合规则、模型能力和结构化校验实现 |
| 真实数据源采集 | 规划中 | 将按来源独立实现采集适配器和登录状态管理 |
| 清洗、过滤与跨来源去重 | 规划中 | 将建立标准化处理与公告指纹机制 |
| Word 报告与任务调度 | 规划中 | 将实现报告生成、定时执行和增量通知 |

> 当前页面中的公告、任务和订阅均为演示数据。Mock 模式会在界面中持续提示，示例链接使用 `.invalid` 保留域名，不代表真实采集结果。

## 技术架构

```text
Vue 3 View
    ↓
Pinia Store / API Service
    ↓
Axios Client
    ├─ Mock Adapter（当前演示模式）
    └─ FastAPI REST API（真实服务模式）
           ↓
       Service / Repository
           ↓
  数据源适配器、数据库、调度器与文档服务
```

### 前端

- Vue 3、TypeScript、Vite
- Element Plus
- Pinia、Vue Router
- Axios、Axios Mock Adapter
- Vitest、Vue Test Utils、ESLint、Prettier

### 后端

- Python 3.12
- FastAPI、Uvicorn
- Pydantic 数据契约
- Pytest、HTTPX、Ruff

## 快速开始

### 启动前端

```bash
cd frontend
npm install
npm run dev
```

开发环境默认启用 Mock API。前端环境变量如下：

```text
VITE_API_BASE_URL=/api/v1
VITE_USE_MOCK=true
```

将 `VITE_USE_MOCK` 设置为 `false` 后，请求会发送到真实后端。生产构建禁止启用 Mock；`vite.config.ts` 会在配置错误时中止构建。

### 启动后端

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

当前可用的后端接口：

```text
GET /api/v1/health
```

启动后可以访问：

- API 文档：`http://127.0.0.1:8000/docs`
- OpenAPI：`http://127.0.0.1:8000/openapi.json`
- 健康检查：`http://127.0.0.1:8000/api/v1/health`

## 页面路由

- `/query`：输入自然语言查询，查看并确认解析条件。
- `/executions/:executionId`：跟踪查询任务的阶段状态和执行进度。
- `/executions/:executionId/results`：查看执行统计、公告列表、详情及报告入口。
- `/subscriptions`：创建和管理定时订阅。

## 项目结构

```text
fusion-tender/
├─ frontend/              Vue 3 前端应用
│  ├─ src/api/            API 客户端
│  ├─ src/components/     业务组件
│  ├─ src/mocks/          Mock 服务与演示数据
│  ├─ src/stores/         Pinia 状态管理
│  ├─ src/views/          页面视图
│  └─ src/tests/          前端测试
├─ backend/               FastAPI 后端工程
│  ├─ app/api/            HTTP 接口层
│  ├─ app/core/           中间件、异常与通用响应
│  ├─ app/schemas/        Pydantic 数据契约
│  └─ tests/              后端测试
└─ docs/                  架构、接口与流程文档
```

## 质量检查

前端：

```bash
cd frontend
npm run lint
npm run type-check
npm run test
npm run build
```

后端：

```powershell
cd backend
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest
```

## 项目文档

- [架构说明](docs/architecture.md)
- [API 契约](docs/api-contract.md)
- [页面流程](docs/ui-flow.md)
- [阶段 1 验收清单](docs/phase-1-acceptance.md)
- [后端目录与职责](docs/backend-structure.md)

## 数据与安全约定

- 本地环境变量、数据库、登录状态、生成文档和采集数据不提交到 Git。
- 每个真实数据源使用独立适配器，避免采集逻辑相互耦合。
- 涉及账号登录的数据源，其 Cookie 和浏览器状态只保存在本地受控目录。
- 使用真实数据源时，应遵守目标网站的服务条款、访问频率限制及适用法律法规。

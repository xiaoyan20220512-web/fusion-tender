# TenderFusion（标讯智汇）

TenderFusion 是一个面向企业招投标信息检索、聚合和持续订阅的智能查询系统。用户使用自然语言描述主题、地区、时间、金额、排除条件和执行频率，系统将其转换为可确认的结构化任务，经多来源采集、条件过滤、项目级去重和增量识别后统一展示，并生成 Word 汇总报告。

## 已实现能力

- 自然语言意图解析：关键词、排除词、地区、绝对/相对日期、金额区间和执行频率。
- 可编辑条件确认：前端可在执行前修改解析结果。
- 持久化执行任务：展示九个处理阶段、来源状态、统计、警告和错误信息。
- 插件化来源：内置明确标识的本地演示适配器，并支持通过 JSON 配置接入公开或已授权的 HTTP JSON 来源。
- 清洗与筛选：按日期、地区、主题、排除词和金额过滤候选公告。
- 项目级去重：优先使用项目编号；缺少编号时组合标题、采购人、地区和日期进行相似度归并。
- 订阅与调度：支持一次、每日和每周任务，以及暂停、恢复、立即运行和删除。
- 订阅级增量：每个订阅维护独立项目快照和内容哈希，只输出新增或发生变化的结果。
- Word 报告：每次执行生成真实 `.docx` 文件并支持下载。
- 双运行模式：保留前端 Mock 模式，也可直接连接 FastAPI 后端。

## 系统架构

```text
Vue 3 页面
  -> Pinia / Axios API
  -> FastAPI 路由
  -> 业务服务与 APScheduler
  -> 来源适配器 -> 清洗过滤 -> 项目级去重 -> 增量快照
  -> SQLAlchemy / SQLite
  -> python-docx 报告
```

前端页面不直接生成业务数据；后端按 API、服务、仓储、模型、处理管线和来源适配器分层。单一来源失败会被记录为警告，其他来源仍可继续执行。

## 快速启动

先启动后端：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

再启动前端：

```powershell
cd frontend
npm install
npm run dev
```

访问 `http://127.0.0.1:5173`。开发环境默认 `VITE_USE_MOCK=false`，Vite 会把 `/api` 请求代理到 `http://127.0.0.1:8000`。API 文档位于 `http://127.0.0.1:8000/docs`。

后端默认启用两路本地演示来源，数据名称和链接均带演示标识；它们用于离线跑通完整业务闭环，不代表真实网站采集结果。

## 接入授权数据源

复制配置模板：

```powershell
Copy-Item backend\config\sources.example.json backend\config\sources.local.json
```

按目标 JSON 接口修改地址、参数和字段路径，将对应来源设为 `enabled: true`。密钥使用 `${环境变量名}` 引用，不要写进配置文件。需要仅使用已配置来源时，可在启动后端前设置：

```powershell
$env:TENDERFUSION_ENABLE_DEMO_SOURCES = "false"
$env:TENDERFUSION_SOURCE_CONFIG = "D:\path\to\sources.local.json"
$env:TENDER_SOURCE_TOKEN = "你的授权令牌"
```

当前通用配置适配器面向 HTTP JSON 接口。HTML 页面、JavaScript 动态页面或需要交互登录的网站，应在 `backend/app/crawlers/` 下新增独立 `CrawlerAdapter`，并在取得站点授权后保存登录状态；不要提交 Cookie、Token 或账号密码。

## 主要 API

```text
POST   /api/v1/intents/parse
POST   /api/v1/executions
GET    /api/v1/executions/{id}
GET    /api/v1/executions/{id}/items
POST   /api/v1/executions/{id}/retry
POST   /api/v1/executions/{id}/cancel
GET    /api/v1/executions/{id}/documents
GET    /api/v1/documents/{id}/download
GET    /api/v1/subscriptions
POST   /api/v1/subscriptions
PATCH  /api/v1/subscriptions/{id}
POST   /api/v1/subscriptions/{id}/pause
POST   /api/v1/subscriptions/{id}/resume
POST   /api/v1/subscriptions/{id}/run-now
DELETE /api/v1/subscriptions/{id}
```

普通接口统一返回 `success`、`data`、`error` 和 `request_id`；文档下载接口直接返回 DOCX 文件流。

## 项目结构

```text
fusion-tender/
├─ frontend/                    Vue 3 + TypeScript 前端
│  └─ src/{api,components,mocks,stores,views,tests}
├─ backend/                     FastAPI 后端
│  ├─ app/api/                  HTTP 接口
│  ├─ app/{intent,crawlers}/    意图解析与来源适配器
│  ├─ app/{processing,services}/处理管线与业务编排
│  ├─ app/{db,models,repositories}/持久化
│  ├─ config/                   来源配置模板
│  └─ tests/                    后端自动化测试
└─ docs/                        架构、接口与项目文档
```

## 质量检查

```powershell
cd frontend
npm run lint
npm run type-check
npm run test
npm run build

cd ..\backend
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pytest
```

## 当前边界

本仓库已实现可运行的本地 MVP 和真实后端闭环。要完成“至少三个真实来源、其中一个需登录”的项目验收，还需要确定目标网站、确认访问许可并提供本地授权状态，再分别编写和验证站点适配器。通知推送、OCR/复杂附件解析、生产级任务队列和数据库迁移也属于后续增强项。

详细说明见 [架构说明](docs/architecture.md)、[API 契约](docs/api-contract.md) 和 [后端结构](docs/backend-structure.md)。

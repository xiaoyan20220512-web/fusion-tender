# TenderFusion 后端目录与职责说明

本文说明 `backend/` 中每个目录和主要文件的职责，并区分：

- **当前已存在**：已经在代码库中创建并可运行。
- **后续计划新增**：第二阶段后续或其他阶段才会创建，当前不能当作已实现功能。

## 1. 当前请求处理路径

当前健康检查接口的调用路径如下：

```text
HTTP GET /api/v1/health
        │
        ▼
app/main.py                 创建 FastAPI 应用
        │
        ▼
app/core/middleware.py      分配并传递 Request ID
        │
        ▼
app/api/router.py           汇总 API 路由
        │
        ▼
app/api/v1/health.py        处理健康检查请求
        │
        ▼
app/schemas/*.py            校验并序列化响应数据
        │
        ▼
HTTP 200 JSON
```

这个分层的目的，是让接口地址、数据结构和业务实现彼此独立。后续更换数据库或修改内部实现时，不需要重写前端调用方式。

## 2. 当前有效目录树

以下目录树排除了 `.venv`、缓存和 `__pycache__` 等生成内容：

```text
backend/
├─ pyproject.toml
├─ README.md
├─ app/
│  ├─ __init__.py
│  ├─ main.py
│  ├─ api/
│  │  ├─ __init__.py
│  │  ├─ router.py
│  │  └─ v1/
│  │     ├─ __init__.py
│  │     └─ health.py
│  ├─ core/
│  │  ├─ __init__.py
│  │  ├─ exceptions.py
│  │  ├─ middleware.py
│  │  └─ responses.py
│  └─ schemas/
│     ├─ __init__.py
│     ├─ common.py
│     └─ health.py
└─ tests/
   ├─ __init__.py
   ├─ conftest.py
   ├─ test_errors.py
   └─ test_health.py
```

## 3. `backend/` 根目录

### `backend/pyproject.toml`

Python 项目的统一配置文件，当前负责：

- 声明项目名称、版本和 Python 版本要求。
- 声明 FastAPI、Uvicorn 等运行依赖。
- 声明 pytest、HTTPX、Ruff 等开发依赖。
- 配置 pytest 的测试目录。
- 配置 Ruff 的格式和静态检查规则。
- 允许使用 `pip install -e ".[dev]"` 以可编辑模式安装项目。

新增依赖应该写在这里，不要只在本机执行 `pip install` 而不记录。

### `backend/README.md`

后端快速操作手册，主要面向开发者，保存：

- 虚拟环境创建命令。
- 依赖安装命令。
- 服务启动命令。
- 当前已经可以测试的接口。

完整架构说明放在本文，README 只保留高频操作。

## 4. `backend/app/`：应用源代码

`app/` 是后端正式业务代码的根包。运行 Uvicorn 时使用：

```powershell
python -m uvicorn app.main:app
```

测试、脚本和 Alembic 都可以导入 `app` 中的模块，但 `app` 不应反向依赖 `tests`。

### `app/__init__.py`

将 `app/` 标记为 Python 包。

这里通常不放启动逻辑、数据库连接或耗时操作，避免仅仅 `import app` 就产生副作用。

### `app/main.py`

FastAPI 应用的组装入口，当前负责：

- 创建 `FastAPI` 实例。
- 设置应用名称、版本、Swagger 和 OpenAPI 地址。
- 注册 Request ID 中间件。
- 注册全局异常处理器。
- 注册 `/api/v1` 路由。
- 暴露 Uvicorn 所需的 `app` 对象。

后续还会在这里组装：

- lifespan 启动和关闭逻辑。
- CORS 中间件。

`main.py` 只负责组装，不应编写意图解析、数据库查询或爬虫逻辑。

## 5. `backend/app/api/`：HTTP 接口层

`api/` 负责把 HTTP 请求转换为后端可以处理的数据，再把结果转换为 HTTP 响应。

这一层可以做：

- 声明 URL、HTTP 方法和状态码。
- 读取路径参数、查询参数和请求体。
- 使用 Pydantic Schema 校验输入输出。
- 调用 service 层。
- 声明 Swagger 文档信息。

这一层不应做：

- 编写爬虫。
- 直接实现模糊去重算法。
- 拼装 Word 文档。
- 执行复杂 SQL。
- 保存网站账号或密钥。

### `app/api/__init__.py`

将 `api/` 标记为 Python 包，目前不包含运行逻辑。

### `app/api/router.py`

API 总路由入口，负责汇总各资源路由。

例如后续新增订阅路由时，会在这里注册：

```python
api_router.include_router(subscription_router, prefix="/subscriptions")
```

最终由 `main.py` 给整个路由树统一添加 `/api/v1` 前缀。

### `app/api/v1/`

第一版 API 的路由目录。把版本放进目录名，可以在未来引入 `/api/v2` 时保留旧客户端兼容性。

该目录建议按业务资源拆分文件：

```text
v1/
├─ health.py
├─ intents.py
├─ executions.py
├─ subscriptions.py
└─ documents.py
```

目前只有 `health.py` 已经存在。

### `app/api/v1/health.py`

当前第一个真实接口：

```text
GET /api/v1/health
```

它只检查 FastAPI 应用进程是否可以正常响应，不检查数据库。数据库连接状态将在后续 `/api/v1/ready` 接口中检查。

## 6. `backend/app/schemas/`：API 数据契约

`schemas/` 保存 Pydantic 模型，用来约束：

- 请求体字段。
- API 响应字段。
- 字段类型、必填规则和枚举值。
- Swagger/OpenAPI 中展示的数据结构。

Schema 是 API 契约，不等同于 SQLAlchemy 数据库模型。

例如：

- `TenderItemRead` 可以包含前端需要的组合字段。
- 数据库中的 `TenderItem` ORM 模型则关注列、索引和外键。
- 二者不应该为了省文件而混成同一个类。

### `app/schemas/__init__.py`

将 `schemas/` 标记为 Python 包。目前不集中导出所有 Schema，避免出现循环导入。

### `app/schemas/common.py`

保存所有接口共用的数据结构：

- `ApiError`：统一错误对象。
- `ApiResponse[T]`：统一成功响应外壳。

统一响应示例：

```json
{
  "success": true,
  "data": {},
  "error": null,
  "request_id": "uuid"
}
```

### `app/schemas/health.py`

保存健康检查接口专用的 `HealthData`，避免把接口专属字段堆进 `common.py`。

后续一个业务资源通常对应一个 Schema 文件，例如：

```text
schemas/intent.py
schemas/execution.py
schemas/subscription.py
schemas/tender.py
schemas/document.py
```

## 7. `backend/tests/`：后端自动化测试

测试目录不参与生产服务运行，用来证明接口和内部模块符合预期。

### `tests/__init__.py`

将测试目录标记为 Python 包。

### `tests/conftest.py`

保存 pytest 共享 fixture。当前提供：

- 异步 HTTP 测试客户端。
- 只在内存中调用 FastAPI 的 ASGI transport。

后续会增加：

- 临时 SQLite 数据库。
- 自动创建和销毁表结构。
- 数据库 Session fixture。
- 常用测试对象工厂。

### `tests/test_health.py`

验证：

- `/api/v1/health` 返回 HTTP 200。
- 响应符合统一 JSON 结构。
- OpenAPI 中确实注册了健康检查路径。

后续测试建议按类型继续拆分：

```text
tests/unit/          纯函数和单模块测试
tests/integration/   数据库、API 和组件组合测试
tests/fixtures/      固定 HTML、JSON 等测试材料
```

## 8. 生成目录：不要手工修改或提交

本地运行后可能看到以下目录。它们不是项目源代码，已经或应该被 `.gitignore` 排除。

### `backend/.venv/`

Python 虚拟环境，包含解释器和全部第三方依赖。

- 每位开发者在本机创建。
- 不提交 Git。
- 不在其中修改第三方包源码。
- 删除后可以通过 `python -m venv .venv` 重建。

### `backend/.pytest_cache/`

pytest 保存的测试缓存。删除不会影响代码。

### `backend/.ruff_cache/`

Ruff 保存的检查缓存。删除不会影响代码。

### `__pycache__/` 和 `*.pyc`

Python 自动生成的字节码缓存，不能提交。

### `backend/tenderfusion_api.egg-info/`

执行可编辑安装后由 setuptools 生成的包元数据，不能手工维护或提交。

## 9. 核心基础设施与后续目录

### `app/core/`（当前已创建）

应用级基础设施，当前结构如下：

```text
core/
├─ exceptions.py   业务异常类型和全局异常处理器
├─ middleware.py   Request ID 中间件
└─ responses.py    通用响应构造函数
```

`config.py` 和完整的日志配置会在进入配置、数据库步骤时按需创建。

以下目录目前尚未创建。只有进入对应小步骤时才创建，避免生成大量空架构。

### `app/db/`

数据库连接基础设施：

```text
db/
├─ base.py         SQLAlchemy Declarative Base 和模型元数据
└─ session.py      AsyncEngine、Session 工厂和请求依赖
```

### `app/models/`

SQLAlchemy ORM 模型，对应数据库表、列、外键、索引和唯一约束。

```text
models/
├─ base.py
├─ search_intent.py
├─ tender.py
├─ execution.py
├─ subscription.py
└─ document.py
```

### `app/repositories/`

封装数据库读写，例如根据 fingerprint 查公告、保存 Execution、查询订阅历史。

Repository 只负责数据访问，不负责决定业务流程。

### `app/services/`

业务编排层，例如：

- 创建查询执行。
- 聚合多来源结果。
- 创建或暂停订阅。
- 生成本次增量公告集合。

API 路由应该调用 service，而不是在路由文件中堆积业务代码。

### `app/intent/`

阶段 3 使用，保存自然语言规则解析、LLM 补充和 Pydantic 校验流程。

### `app/crawlers/`

阶段 4 使用，保存统一 Crawler 接口和各网站独立适配器：

```text
crawlers/
├─ base.py
├─ registry.py
└─ sources/
   ├─ public_source_a.py
   ├─ public_source_b.py
   └─ login_source.py
```

每个来源必须相互隔离，不能把多个网站的选择器写进同一个文件。

### `app/processing/`

阶段 5 使用，保存内容清洗、日期过滤、地区过滤、主题过滤和跨网站去重。

### `app/documents/`

阶段 6 使用，保存 Word 报告生成和安全文件名处理。

### `app/scheduler/`

阶段 7 使用，保存 APScheduler 注册、恢复、暂停和幂等执行逻辑。

### `backend/alembic/`

数据库迁移脚本目录。每次数据库结构变化都通过迁移记录，不手工修改生产数据库。

### `backend/data/`

本地开发数据目录，可能保存：

- SQLite 数据库文件。
- 生成的 Word 文件。
- 本地 Playwright 登录状态。

数据库、生成文件、Cookie 和登录状态均不能提交 Git。

## 10. 模块依赖方向

后续应保持以下单向依赖：

```text
api -> schemas + services
services -> repositories + domain processing
repositories -> models + db
models -> db.base
crawlers -> crawler base + schemas/domain drafts
core -> 可被其他层使用，但不依赖具体业务层
```

需要避免：

- `models` 导入 `api`。
- `repositories` 调用路由函数。
- Crawler 直接操作前端响应。
- Schema 建立数据库连接。
- `main.py` 包含具体业务算法。

## 11. 新增一个接口时的标准步骤

以后每次新增接口，建议按以下顺序进行：

1. 在 `schemas/` 定义请求和响应结构。
2. 在对应 service 中实现业务规则。
3. 如需数据库，在 repository 中实现数据访问。
4. 在 `api/v1/` 添加路由。
5. 在 `api/router.py` 注册路由。
6. 添加成功、参数错误和异常测试。
7. 运行 Ruff、pytest 和真实 HTTP 请求。
8. 由你手工测试接口，通过后再进入下一步。

当前已完成 `/api/v1/health`、Request ID 和统一的 404、422、500 错误响应。按你的选择跳过 `/api/v1/ready`；下一步是配置管理和数据库基础工程。

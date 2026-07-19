# 后端目录与职责

```text
backend/
├─ app/
│  ├─ api/              FastAPI 路由和依赖
│  ├─ core/             配置、Request ID、异常和统一响应
│  ├─ crawlers/         来源协议、注册表、演示与 HTTP JSON 适配器
│  ├─ db/               AsyncEngine、Session 和建表入口
│  ├─ intent/           中文自然语言规则解析
│  ├─ models/           SQLAlchemy ORM 模型
│  ├─ processing/       清洗、过滤、指纹、哈希和去重
│  ├─ repositories/     数据访问
│  ├─ schemas/          Pydantic API 契约
│  └─ services/         执行、订阅、调度、序列化和 Word 生成
├─ config/              数据源配置模板
├─ data/                本地数据库和生成文件，不提交 Git
├─ tests/               单元与工作流测试
└─ pyproject.toml       依赖、pytest 和 Ruff 配置
```

## 依赖方向

```text
api -> schemas + services
services -> repositories + crawlers + processing
repositories -> models + db
models -> db.base
```

API 层不编写采集、去重或 Word 拼装逻辑；来源适配器不操作数据库和 HTTP 响应。新增站点时实现 `CrawlerAdapter.search()` 并在注册表中装配即可，站点选择器、鉴权和异常不会污染其他来源。

## 核心数据表

- `intent_parses`：自然语言解析记录。
- `executions`：执行快照、阶段、统计和来源运行状态。
- `tender_items`：执行结果和字段证据。
- `subscriptions`：调度条件和最近运行状态。
- `subscription_snapshots`：订阅级项目哈希与变化类型。
- `documents`：生成报告元信息、路径和 SHA-256。

当前开发环境启动时使用 `create_all` 自动建表。进入多人协作或生产部署前，应引入 Alembic 迁移并将 SQLite 替换为 PostgreSQL 等服务型数据库。

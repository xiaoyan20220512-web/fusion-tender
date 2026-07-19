# TenderFusion Backend

FastAPI 后端已实现意图解析、执行任务、来源适配、过滤去重、订阅调度、增量快照和 Word 报告生成。

## 启动

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

启动时会自动创建 SQLite 表并启动订阅扫描器。Swagger 地址为 `http://127.0.0.1:8000/docs`。

## 环境变量

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `TENDERFUSION_DATABASE_URL` | `backend/data/tenderfusion.db` | SQLAlchemy 异步数据库地址 |
| `TENDERFUSION_DATA_DIR` | `backend/data` | 本地数据目录 |
| `TENDERFUSION_GENERATED_DIR` | `backend/data/generated` | Word 报告目录 |
| `TENDERFUSION_SOURCE_CONFIG` | `backend/config/sources.local.json` | 授权 JSON 来源配置 |
| `TENDERFUSION_ENABLE_DEMO_SOURCES` | `true` | 是否启用本地演示来源 |
| `TENDERFUSION_SCHEDULER_ENABLED` | `true` | 是否启动订阅扫描器 |

来源配置模板见 `config/sources.example.json`。配置中的敏感请求头应引用环境变量，本地配置已被 Git 忽略。

## 验证

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pytest
```

测试覆盖中文意图解析、HTTP JSON 来源映射、筛选、跨来源去重、完整执行、DOCX 下载以及订阅二次运行不重复输出。

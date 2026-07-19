# TenderFusion Backend

阶段 2 采用逐接口实现和验收。

## 创建环境

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## 启动

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## 当前可测试接口

```text
GET /api/v1/health
```

成功响应和错误响应都会返回 `X-Request-ID` 响应头；调用方也可以传入只包含字母、数字、点、下划线或连字符且不超过 64 位的 `X-Request-ID`。

```powershell
curl.exe -i -H "X-Request-ID: manual-test-001" http://127.0.0.1:8000/api/v1/health
curl.exe -i -H "X-Request-ID: manual-test-404" http://127.0.0.1:8000/api/v1/not-found
```

第二个命令用于验证统一的 404 错误响应，不是业务接口。

后端目录、主要文件和后续规划说明见
[`../docs/backend-structure.md`](../docs/backend-structure.md)。

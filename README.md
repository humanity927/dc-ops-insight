# DC OpsInsight（智维数据中心运行大屏）

`DC OpsInsight` 是一个面向数据中心运行监控场景的数据可视化大屏项目。项目基于 `data` 目录中的真实采集数据，完成时间戳解析、数据清洗、MySQL 入库、指标汇总、健康评分、阈值告警和 NOC 风格前端展示。

## 技术架构

- 后端：Python、FastAPI、SQLAlchemy、Pydantic、Pandas
- 数据库：MySQL 8，开发环境也支持 SQLite 作为自动化测试替身
- 前端：Vue 3、TypeScript、Vite、ECharts
- 测试：pytest、httpx、Vitest、Playwright
- 日志：structlog，输出控制台与 `logs/backend.log`
- 质量：ruff、black、mypy、eslint、prettier、pre-commit

## 目录结构

```text
backend/app/
  api/          FastAPI 路由
  analytics/    指标汇总、健康评分、告警生成
  core/         配置与日志
  db/           SQLAlchemy 模型与 Alembic 迁移
  ingestion/    数据读取、时间戳解析、入库脚本
frontend/src/
  api/          前端 API 客户端
  components/   面板、统计卡、图表容器
  views/        数据中心大屏页面
  styles/       大屏样式
tests/          前后端测试与 Playwright 验收
data/           原始数据集
```

## 数据说明

| 文件 | 表/用途 | 说明 |
| --- | --- | --- |
| `host_detail.dat` | `host_detail` | 服务器基础信息，包括主机 ID、主机名、负责人、型号、机房和机柜 |
| `mod_detail.dat` | `mod_detail` | 指标编码、类型、中文说明、单位和分类标签 |
| `disk_tsar.dat` | `tsar_detail` | 磁盘类监控指标采集记录 |
| `pref_tsar.dat` | `tsar_detail` | CPU、内存、网络、负载、进程等性能指标采集记录 |

数据文件使用 Tab 分隔，采集明细中的 `ts` 字段为毫秒级时间戳。导入过程会解析为北京时间，并生成 `metric_hourly_summary` 与 `metric_daily_summary`。

## 环境要求

- Python 3.11+，本项目开发机使用 `D:/A` 下的 Anaconda Python
- Node.js 20+
- MySQL 8
- Docker Desktop，可选，用于启动隔离 MySQL

## 启动步骤

1. 安装依赖：

```powershell
D:\A\Scripts\pip.exe install -r backend\requirements.txt
cd frontend
npm.cmd install
```

2. 准备配置：

```powershell
Copy-Item .env.example .env
```

按需修改 `.env` 中的 `DATABASE_URL`。Docker Compose 默认使用 `127.0.0.1:3307`，避免和本机 MySQL `3306` 冲突。

3. 启动 MySQL：

```powershell
docker compose up -d mysql
```

也可以使用本机 MySQL，只需确保已创建 `dc_ops_insight` 数据库。

4. 导入数据：

```powershell
cd backend
$env:PYTHONPATH="."
D:\A\python.exe -m app.ingestion.cli ingest
```

5. 启动服务：

```powershell
D:\A\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
cd frontend
npm.cmd run dev -- --host 127.0.0.1 --port 5173
```

浏览器访问：

```text
http://127.0.0.1:5173
```

## 测试方法

```powershell
cd backend
$env:PYTHONPATH="."
D:\A\python.exe -m pytest

cd ..\frontend
npm.cmd run test
npm.cmd run test:e2e
```

## 代码质量

```powershell
cd backend
D:\A\python.exe -m ruff check app tests
D:\A\python.exe -m black app tests
D:\A\python.exe -m mypy app

cd ..\frontend
npm.cmd run lint
npm.cmd run format
```

## 常见问题

- `npm` 在 PowerShell 中被执行策略拦截：使用 `npm.cmd`。
- Docker MySQL 端口冲突：修改 `docker-compose.yml` 中的 `3307:3306`。
- 本机 MySQL 连接失败：检查 `.env` 的 `DATABASE_URL`、数据库名、用户名和密码。
- 页面图表为空：先确认 `/api/health` 与 `/api/dashboard` 正常返回，再重新执行数据导入。

## 许可证

本项目使用 MIT License 开源，详见 [LICENSE](./LICENSE)。

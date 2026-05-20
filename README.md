# 大模型下线监控通知平台 (Large Model Offline Monitor & Notifier)

大模型下线监控通知平台是一个专为国内主流大模型服务（当前已支持**阿里云百炼平台**、**火山引擎豆包平台**）打造的轻量级、防重、全自动的监控与通知系统。

本平台提供直观美观的**玻璃拟态暗黑大盘**进行下线数据可视化，同时支持通过统一的 HTTP 接口触发抓取，并向钉钉机器人推送格式化的 Markdown 下线通知卡片。

---

## ✨ 核心特性

- **🤖 双平台智能解析**：
  - **阿里云百炼**：通过抓取官方公告 RSS 订阅源，精准过滤并用正则匹配提取下线模型名称与退役时间。
  - **火山引擎豆包**：解析产品公告 HTML 页面，通过 BeautifulSoup 分析表格数据，精准提取模型和下线日期。
- **🛡️ 严格防重推送机制**：通过数据库对下线数据的联合唯一索引 `(platform_id, model_name, offline_date)`，确保同一记录多次抓取绝不重复落库，避免钉钉群消息被垃圾推送轰炸。
- **🔌 极轻量触发设计**：取消了应用内部的繁重定时任务调度，改为纯 HTTP API 触发，完美契合企业现有的调度平台（如 Crontab, Airflow, Jenkins, 宝塔等）。
- **🌌 炫酷的前后端单体大盘**：
  - 基于 **Vite + Vue 3** 开发，采用现代科技感爆棚的**暗黑玻璃拟态 (Glassmorphism)** 视觉设计。
  - 前后端**不分离打包**，通过 FastAPI 统一静态代理，部署时只需运行一个端口服务。
  - 支持在前端页面中“一键点击立即扫描”触发实时抓取任务。
- **💾 双数据库无缝切换**：
  - 默认使用零配置的本地 **SQLite** 数据库，解压即用。
  - 支持一键切换到生产级 **MySQL** 数据库，提供完善的数据持久化能力。

---

## 🏗️ 架构设计

系统设计为轻量单体应用：
- **前端 (Vue 3)** -> 被打包输出至后端静态资源目录目录。
- **后端 (FastAPI)** -> 提供 RESTful API 并代理前端静态页面。
- **数据库 (SQLAlchemy)** -> 支持多平台结构和模型记录防重。
- **消息层 (DingTalk)** -> 对外推送卡片。

---

## 🚀 快速开始

我们推荐使用 **Docker Compose** 部署，无需本地配置任何 Node.js 或 Python 环境，一键即可运行。

### 方法一：通过 Docker Compose 部署 (推荐 🌟)

1. 克隆项目到本地。
2. 打开 `docker-compose.yml`，在环境变量中配置你的**钉钉 Webhook 地址**：
   ```yaml
     web:
       # ...
       environment:
         - DINGTALK_WEBHOOK=https://oapi.dingtalk.com/robot/send?access_token=你的Token
   ```
3. 在项目根目录下运行一键启动命令：
   ```bash
   docker compose up -d --build
   ```
4. 启动完成后，在浏览器中访问：`http://localhost:8000` 即可使用大盘。
5. （可选）如果想查看实时日志，运行：
   ```bash
   docker compose logs -f web
   ```

---

### 方法二：本地手动运行 (SQLite 零配置)

如果你不想使用 Docker，也可以使用 `uv` 或 `python` 进行本地启动。

#### 1. 前端打包
```bash
cd frontend
npm install
npm run build
cd ..
```

#### 2. 后端运行
你可以直接使用本地零配置的 SQLite 运行：
```bash
# 使用 uv 启动（推荐）
uv venv
uv pip install -r requirements.txt
uv run python backend/main.py

# 或者使用系统自带的 python 启动
pip install -r requirements.txt
python backend/main.py
```
服务将在 `http://localhost:8000` 启动，并在项目根目录自动创建本地 SQLite 数据库文件 `model_offline.db`。

---

## ⚙️ 环境配置项 (Environment Variables)

系统支持通过环境变量进行定制化配置，无论是 Docker 环境还是本地 `.env` 文件均可生效：

| 配置项 | 默认值 | 说明 |
| :--- | :--- | :--- |
| `DB_TYPE` | `sqlite` | 数据库类型，可选 `sqlite` 或 `mysql` |
| `DB_HOST` | `localhost` | MySQL 主机地址（当 `DB_TYPE=mysql` 时有效） |
| `DB_PORT` | `3306` | MySQL 端口号 |
| `DB_USER` | `root` | MySQL 用户名 |
| `DB_PASS` | `root` | MySQL 密码 |
| `DB_NAME` | `model_offline_notify` | 数据库名称 |
| `DINGTALK_WEBHOOK` | `""` | 钉钉群机器人的 Webhook 推送地址，留空则不推送 |

---

## 🔌 触发与查询 API 接口

平台开放了极简的 API，可方便地接入你的定时调度系统：

### 1. 手动/定时触发全平台抓取
- **请求方法**：`POST`
- **请求地址**：`http://localhost:8000/api/trigger/run`
- **请求参数**：无
- **返回结果**：
  ```json
  {
    "status": "success",
    "message": "Scraping completed.",
    "summary": {
      "processed_announcements": 12,
      "new_offline_models_found": 3,
      "notifications_sent": 1
    }
  }
  ```

### 2. 获取已录入的下线模型列表 (大盘数据源)
- **请求方法**：`GET`
- **请求地址**：`http://localhost:8000/api/dashboard/models`
- **返回结果**：
  ```json
  [
    {
      "id": 1,
      "platform_name": "阿里云百炼",
      "model_name": "qwen-turbo-v1",
      "offline_date": "2026-06-30",
      "announcement_title": "通义千问老版本模型下线通知",
      "announcement_url": "https://help.aliyun.com/...",
      "created_at": "2026-05-20T12:00:00"
    }
  ]
  ```

---

## 📅 如何设置定时自动化调度？

由于本平台将定时任务交给了更专业的外部工具，因此你可以配置以下几种常见触发方式：

### 1. Linux Crontab (最简便)
若你在 Linux 服务器部署，只需在系统的 crontab 中配置一个定时 curl 任务（例如每天凌晨 2 点触发一次）：
```bash
0 2 * * * curl -X POST http://localhost:8000/api/trigger/run
```

### 2. 宝塔面板
在“宝塔面板” -> “计划任务”中创建一个 `Shell 脚本` 定时任务，脚本内容写入：
```bash
curl -X POST http://localhost:8000/api/trigger/run
```

### 3. Airflow 或其他工作流平台
直接创建一个 `SimpleHttpOperator`，设置为 `POST` 方法，请求地址指向 `/api/trigger/run` 即可。

---

## 📄 许可证

本项目基于 MIT 协议开源。

# 基础镜像使用 Python 3.11-slim
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 环境变量：防止 python 生成 pyc，保证 stdout 实时打印
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV SHELL=/bin/bash

# 安装系统基础依赖：git、curl、ca-certificates、编译依赖工具
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    ca-certificates \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 安装 Node.js 20 与 npm
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# 从 uv 官方镜像中复制 uv 二进制文件以加速依赖安装
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 全局配置 git safe directory 避免权限及安全检查报错
RUN git config --global --add safe.directory /app

# 1. 复制 Python 依赖定义文件以利用缓存
COPY pyproject.toml uv.lock ./
RUN uv pip install --system --no-cache -r pyproject.toml

# 2. 复制前端的依赖定义文件并预装 Node 依赖
COPY frontend/package*.json ./frontend/
RUN cd frontend && npm install --quiet

# 3. 复制项目所有内容（包括 .git 现场）
COPY . .

# 4. 锁定起始现场：强制检出初始状态的代码 commit_id，并重置工作区确保干净
RUN git checkout -f c1cc3aaac122089bfc7cc67590abfd0f1528fe8d && git reset --hard HEAD

# 暴露端口
EXPOSE 8000

# 默认启动命令：运行 FastAPI 后端服务
CMD ["python", "backend/main.py"]

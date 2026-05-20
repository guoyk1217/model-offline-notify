# Stage 1: Build Frontend
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: Run Python Backend
FROM python:3.11-slim
WORKDIR /app

# 从 uv 官方镜像中复制 uv 二进制文件
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 仅复制依赖定义文件以利用 Docker 缓存
COPY pyproject.toml uv.lock ./
RUN uv pip install --system --no-cache -r pyproject.toml

COPY backend/ ./backend/
# Copy the built frontend files to the backend static directory
COPY --from=frontend-builder /app/backend/static ./backend/static

EXPOSE 8000

ENV DB_TYPE=mysql
ENV DB_HOST=db
ENV DB_PORT=3306
ENV DB_USER=root
ENV DB_PASS=root
ENV DB_NAME=model_offline_notify

CMD ["python", "backend/main.py"]

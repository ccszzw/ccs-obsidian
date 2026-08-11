#!/usr/bin/env bash
# 流浪动物防重复救助系统 - 后端部署脚本(Ubuntu/CentOS + Docker)
set -euo pipefail

cd "$(dirname "$0")/.."

echo "==> 检查 Docker"
command -v docker >/dev/null || { echo "请先安装 Docker"; exit 1; }
command -v docker >/dev/null && docker compose version >/dev/null || { echo "请安装 docker compose"; exit 1; }

echo "==> 准备 .env"
if [ ! -f .env ]; then
  cp .env.example .env
  echo "已从 .env.example 生成 .env,请编辑后重新运行本脚本"
  exit 1
fi

echo "==> 构建并启动"
docker compose up -d --build

echo "==> 等待服务就绪"
for i in $(seq 1 30); do
  if curl -sf http://127.0.0.1:8000/health >/dev/null; then
    echo "服务已启动: http://127.0.0.1:8000"
    echo "接口文档: http://127.0.0.1:8000/docs"
    exit 0
  fi
  sleep 2
done

echo "服务启动超时,查看日志: docker compose logs backend"
exit 1

#!/usr/bin/env bash
set -e

echo "启动 EduInsight 服务..."

# Ensure docker services are up
docker compose up -d

# Activate venv
source .venv/bin/activate

# Start API in background
echo "启动 API 服务 (port 8000)..."
uvicorn eduinsight_ai.api.main:app --host 0.0.0.0 --port 8000 &
API_PID=$!

# Start Streamlit
echo "启动管理控制台 (port 8501)..."
streamlit run streamlit/app.py --server.port 8501 --server.headless true &
ST_PID=$!

echo ""
echo "=============================="
echo " EduInsight 已启动"
echo "=============================="
echo ""
echo "  管理控制台:  http://localhost:8501"
echo "  API 文档:    http://localhost:8000/docs"
echo "  WeWe-RSS:    http://localhost:4000/dash"
echo ""
echo "  按 Ctrl+C 停止所有服务"
echo ""

# Trap Ctrl+C to kill both
trap "echo '正在停止...'; kill $API_PID $ST_PID 2>/dev/null; exit 0" INT TERM

# Wait for either to exit
wait

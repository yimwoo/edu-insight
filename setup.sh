#!/usr/bin/env bash
set -e

echo "=============================="
echo " EduInsight 一键安装部署"
echo "=============================="
echo ""

# 1. Python venv
if [ ! -d ".venv" ]; then
    echo "[1/4] 创建 Python 虚拟环境..."
    python3 -m venv .venv
else
    echo "[1/4] Python 虚拟环境已存在，跳过。"
fi

source .venv/bin/activate

# 2. Install dependencies
echo "[2/4] 安装 Python 依赖..."
pip install -q -e ".[dev]"

# 3. .env
if [ ! -f ".env" ]; then
    echo "[3/4] 创建 .env 配置文件..."
    cp .env.example .env
    echo ""
    echo "  ⚠  请编辑 .env 文件，配置 LLM API Key："
    echo "     vim .env"
    echo ""
    echo "  设置以下任一项（取决于你的 LLM provider）："
    echo "     OPENAI_API_KEY=sk-..."
    echo "     ANTHROPIC_API_KEY=sk-ant-..."
    echo "     DEEPSEEK_API_KEY=sk-..."
    echo ""
    echo "  如果使用自定义 OpenAI 兼容端点，还需设置："
    echo "     OPENAI_API_BASE=https://your-endpoint/v1"
    echo ""
else
    echo "[3/4] .env 已存在，跳过。"
fi

# 4. Docker services
echo "[4/4] 启动 Docker 服务（Postgres, Redis, OpenSearch, WeWe-RSS）..."
docker compose up -d

echo ""
echo "=============================="
echo " 安装完成！"
echo "=============================="
echo ""
echo "后续步骤："
echo ""
echo "  1. 确认 .env 中已配置 LLM API Key"
echo ""
echo "  2. 配置 LLM 模型（可选，默认 openai/gpt-4o-mini）："
echo "     vim llm_config.yaml"
echo ""
echo "  3. 启动服务："
echo "     source .venv/bin/activate"
echo "     ./start.sh"
echo ""
echo "  4. 打开管理控制台："
echo "     http://localhost:8501"
echo ""
echo "  5. 添加微信公众号（首次使用）："
echo "     a. 打开 WeWe-RSS 管理界面: http://localhost:4000/dash"
echo "     b. 用微信扫码登录微信读书"
echo "     c. 在 EduInsight 控制台「数据源管理」中粘贴文章链接添加公众号"
echo ""

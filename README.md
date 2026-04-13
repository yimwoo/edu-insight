# EduInsight

教学研究与教学竞赛素材 AI 系统。自动采集微信公众号文章，进行结构化萃取，生成研究主题和竞赛方案。

## 功能

- **公众号采集** — 通过 WeWe-RSS 订阅微信公众号，每天自动同步文章（5:35 / 17:35）
- **内容处理** — 微信文章 HTML 自动提取正文，转 Markdown，智能分块
- **LLM 结构化萃取** — 自动识别文章类别、学科领域、教学方法、创新点、竞赛适配度
- **研究主题生成** — 输入关键词，AI 生成 3-5 个研究主题建议
- **竞赛方案生成** — 输入主题和约束条件，AI 生成完整的教学竞赛方案
- **管理控制台** — Streamlit Web 界面，一站式管理数据源、浏览文章、生成素材

## 前置要求

- Python >= 3.11
- Docker & Docker Compose
- LLM API Key（OpenAI / Anthropic / DeepSeek / 或其他 OpenAI 兼容端点）

## 一键安装

```bash
git clone <repo-url> edu-insight
cd edu-insight
./setup.sh
```

`setup.sh` 会自动完成：创建 Python 虚拟环境、安装依赖、生成 `.env` 配置文件、启动 Docker 服务。

## 配置

### 1. LLM API Key

编辑 `.env`，设置你的 LLM provider API Key：

```bash
# OpenAI
OPENAI_API_KEY=sk-...

# 或 Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# 或 DeepSeek
DEEPSEEK_API_KEY=sk-...

# 如果使用自定义 OpenAI 兼容端点（如 Azure、OCA 等）
OPENAI_API_KEY=your-token
OPENAI_API_BASE=https://your-endpoint/v1
```

### 2. LLM 模型选择

编辑 `llm_config.yaml`：

```yaml
# 默认模型（litellm 格式：provider/model-name）
default_model: openai/gpt-4o-mini

# 按任务指定不同模型（可选）
models:
  extraction: null    # 结构化萃取，null 表示用默认模型
  generation: null    # 主题/方案生成

temperature: 0.3
max_tokens: 4096
```

常用模型配置示例：

| Provider | default_model | 需要的环境变量 |
|----------|--------------|--------------|
| OpenAI | `openai/gpt-4o-mini` | `OPENAI_API_KEY` |
| Anthropic | `anthropic/claude-sonnet-4-20250514` | `ANTHROPIC_API_KEY` |
| DeepSeek | `deepseek/deepseek-chat` | `DEEPSEEK_API_KEY` |
| Ollama (本地) | `ollama/qwen2.5` | 无需 Key，需运行 Ollama |

### 3. WeWe-RSS 认证码

`.env` 中的 `WEWE_RSS_AUTH_CODE` 默认为 `eduinsight123`，可自行修改。

## 启动

```bash
source .venv/bin/activate
./start.sh
```

启动后可访问：

| 服务 | 地址 |
|------|------|
| 管理控制台 | http://localhost:8501 |
| API 文档 | http://localhost:8000/docs |
| WeWe-RSS 管理 | http://localhost:4000/dash |

按 `Ctrl+C` 停止所有服务。

也可以分别启动各服务：

```bash
# Docker 基础设施
docker compose up -d

# API 服务
uvicorn eduinsight_ai.api.main:app --host 0.0.0.0 --port 8000

# 管理控制台
streamlit run streamlit/app.py --server.port 8501
```

## 使用流程

### 首次使用：登录微信读书

WeWe-RSS 通过微信读书获取公众号文章，首次需要扫码登录：

1. 打开 http://localhost:4000/dash
2. 输入认证码（默认 `eduinsight123`）
3. 点击登录，用微信扫码确认

### 添加公众号

1. 在微信中找到目标公众号，打开任意一篇文章，复制链接
2. 打开管理控制台 http://localhost:8501 → 「数据源管理」
3. 粘贴文章链接 → 点击「识别公众号」→ 确认添加
4. 系统会自动拉取历史文章，之后每天 5:35 和 17:35 自动同步新文章

### 浏览文章与萃取

1. 管理控制台 → 「文章浏览」
2. 选择公众号 → 点击文章展开
3. 查看正文（Markdown 格式）
4. 点击「执行萃取」→ 查看 LLM 结构化分析结果

### 生成研究主题

1. 管理控制台 → 「生成工具」→ 「研究主题生成」
2. 输入研究方向（如"AI赋能教学设计创新"）
3. 点击「生成主题」→ 查看 3-5 个研究主题建议

### 生成竞赛方案

1. 管理控制台 → 「生成工具」→ 「竞赛方案生成」
2. 输入竞赛主题、选择教育层次、填写授课时长
3. 点击「生成方案」→ 查看完整的教学竞赛方案

## 项目结构

```
edu-insight/
  src/eduinsight_ai/     # 后端 Python 包
    api/                 # FastAPI 应用与路由
    config/              # 运行时配置与 LLM 客户端
    processing/          # HTML→Markdown→分块
    extraction/          # LLM 结构化萃取
    agent/               # 研究代理（主题/方案生成）
    ingestion/           # 数据源连接器
    rag/                 # 检索器与上下文构建
    ...
  streamlit/             # 管理控制台（Streamlit）
    app.py               # 入口与首页
    pages/               # 各功能页面
    lib/                 # API 客户端封装
  llm_config.yaml        # LLM 模型配置
  docker-compose.yml     # 基础设施服务
  setup.sh               # 一键安装
  start.sh               # 一键启动
```

## Docker 服务

| 服务 | 镜像 | 端口 | 用途 |
|------|------|------|------|
| PostgreSQL | postgres:16-alpine | 5432 | 数据存储 |
| Redis | redis:7-alpine | 6379 | 消息队列与缓存 |
| OpenSearch | opensearch:2.14.0 | 9200 | 全文检索与向量搜索 |
| WeWe-RSS | wewe-rss-sqlite:latest | 4000 | 微信公众号 RSS 订阅 |

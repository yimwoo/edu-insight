import sys
from pathlib import Path

# Allow imports from streamlit/lib and src/
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import streamlit as st
from lib.wewe_client import WeWeClient

st.set_page_config(
    page_title="EduInsight 管理控制台",
    page_icon="📚",
    layout="wide",
)

st.title("EduInsight 管理控制台")

# Sidebar
st.sidebar.markdown("### EduInsight")
st.sidebar.markdown("教学研究与竞赛素材 AI 系统")
st.sidebar.divider()
st.sidebar.markdown("**服务状态**")

# Dashboard stats
try:
    client = WeWeClient()
    feeds = client.list_feeds()
    total_articles = sum(1 for _ in feeds)  # feed count as proxy

    col1, col2 = st.columns(2)
    with col1:
        st.metric("订阅公众号", len(feeds))
    with col2:
        # Count articles from all feeds
        article_count = 0
        for feed in feeds:
            articles = client.list_articles(feed["id"], page=1, page_size=1)
            # We can't get total count easily, just show feed count
        st.metric("数据源数量", len(feeds))

    st.sidebar.success("WeWe-RSS: 在线")
except Exception as e:
    st.error(f"无法连接 WeWe-RSS: {e}")
    st.sidebar.error("WeWe-RSS: 离线")

try:
    from lib.api_client import EduInsightClient
    api = EduInsightClient()
    health = api.health()
    st.sidebar.success(f"API: {health.get('status', 'ok')}")
except Exception:
    st.sidebar.error("API: 离线")

st.divider()
st.markdown("""
### 快速导航

- **数据源管理** — 添加和管理微信公众号订阅
- **文章浏览** — 查看文章内容，执行 LLM 结构化萃取
- **生成工具** — 生成研究主题和教学竞赛方案

使用左侧导航栏切换页面。
""")

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

import streamlit as st
from lib.wewe_client import WeWeClient

st.set_page_config(page_title="文章浏览 - EduInsight", layout="wide")
st.title("文章浏览")

client = WeWeClient()

# --- Feed selector ---
try:
    feeds = client.list_feeds()
except Exception as e:
    st.error(f"无法获取公众号列表: {e}")
    feeds = []

if not feeds:
    st.info("暂无订阅公众号，请先在「数据源管理」中添加。")
    st.stop()

feed_names = {f["id"]: f["mpName"] for f in feeds}
selected_feed_id = st.selectbox(
    "选择公众号",
    options=list(feed_names.keys()),
    format_func=lambda x: feed_names[x],
)

# --- Article list ---
if selected_feed_id:
    articles = client.list_articles(selected_feed_id, page=1, page_size=50)

    if not articles:
        st.info("该公众号暂无文章，请尝试同步。")
        st.stop()

    st.subheader(f"{feed_names[selected_feed_id]} — {len(articles)} 篇文章")

    # Load full content from atom feed (cached)
    @st.cache_data(ttl=300, show_spinner=False)
    def load_feed_content(feed_id: str) -> dict[str, str]:
        """Load full HTML content from atom feed, keyed by article title."""
        atom_xml = client.get_feed_atom(feed_id)
        root = ET.fromstring(atom_xml)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        content_map = {}
        for entry in root.findall("atom:entry", ns):
            title_el = entry.find("atom:title", ns)
            content_el = entry.find("atom:content", ns)
            if title_el is not None and title_el.text and content_el is not None and content_el.text:
                content_map[title_el.text] = content_el.text
        return content_map

    feed_content = load_feed_content(selected_feed_id)

    for article in articles:
        title = article.get("title", "无标题")
        pub_time = WeWeClient.format_time(article.get("publishTime"))

        with st.expander(f"{title}  ·  {pub_time}"):
            html_content = feed_content.get(title)

            if not html_content:
                st.warning("全文内容暂未同步，请在数据源管理中触发同步。")
                continue

            # Tab layout: content | extraction
            tab_content, tab_extract = st.tabs(["正文", "LLM 萃取"])

            with tab_content:
                from eduinsight_ai.processing.service import ProcessingService

                processor = ProcessingService()
                md_doc = processor.html_to_markdown(html_content, title=title)

                if md_doc.text:
                    st.markdown(md_doc.text)
                else:
                    st.warning("正文提取为空（可能是图片型文章）。")

            with tab_extract:
                extract_key = f"extract_{article['id']}"
                if st.button("执行萃取", key=f"btn_{article['id']}"):
                    if not md_doc.text or len(md_doc.text) < 50:
                        st.warning("正文内容太少，无法进行萃取。")
                    else:
                        with st.spinner("LLM 萃取中..."):
                            try:
                                from eduinsight_ai.extraction.service import LLMExtractor
                                from eduinsight_ai.shared.utils import new_id

                                extractor = LLMExtractor()
                                result = extractor.extract(
                                    str(new_id()), title, md_doc.text
                                )
                                st.session_state[extract_key] = result
                            except Exception as e:
                                st.error(f"萃取失败: {e}")

                if extract_key in st.session_state:
                    r = st.session_state[extract_key]
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**类别**: {r.category}")
                        st.markdown(f"**学科领域**: {', '.join(r.domain_subject) or '-'}")
                        st.markdown(f"**教育层次**: {', '.join(r.education_level) or '-'}")
                        st.markdown(f"**教学方法**: {', '.join(r.methods) or '-'}")
                    with col2:
                        st.markdown(f"**创新点**: {', '.join(r.innovation) or '-'}")
                        st.markdown(f"**标签**: {', '.join(r.tags) or '-'}")
                        fit = "✅ 适合" if r.competition_fit.is_fit else "❌ 不适合"
                        st.markdown(f"**竞赛适配**: {fit}")
                        st.markdown(f"**理由**: {r.competition_fit.reason}")

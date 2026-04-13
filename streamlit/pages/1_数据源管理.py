import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

import streamlit as st
from lib.wewe_client import WeWeClient

st.set_page_config(page_title="数据源管理 - EduInsight", layout="wide")
st.title("数据源管理")

client = WeWeClient()

# --- Add new account ---
st.subheader("添加公众号")
st.caption("粘贴该公众号的任意一篇文章链接，系统会自动识别公众号并添加订阅。")

article_url = st.text_input("文章链接", placeholder="https://mp.weixin.qq.com/s/xxxxxx")

if st.button("识别公众号", disabled=not article_url):
    with st.spinner("正在识别公众号..."):
        try:
            results = client.get_mp_info(article_url.strip())
            if results:
                mp = results[0]
                st.session_state["pending_mp"] = mp
            else:
                st.error("未能识别公众号，请检查链接是否正确。")
        except Exception as e:
            st.error(f"识别失败: {e}")

if "pending_mp" in st.session_state:
    mp = st.session_state["pending_mp"]
    st.info(f"**{mp['name']}** — {mp.get('intro', '')}")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("确认添加"):
            try:
                client.add_feed(mp)
                st.success(f"已添加: {mp['name']}")
                del st.session_state["pending_mp"]
                st.rerun()
            except Exception as e:
                st.error(f"添加失败: {e}")
    with col2:
        if st.button("取消"):
            del st.session_state["pending_mp"]
            st.rerun()

st.divider()

# --- Feed list ---
st.subheader("已订阅公众号")

try:
    feeds = client.list_feeds()
except Exception as e:
    st.error(f"无法获取公众号列表: {e}")
    feeds = []

if not feeds:
    st.info("暂无订阅，请在上方添加公众号。")
else:
    for feed in feeds:
        with st.container():
            cols = st.columns([4, 2, 1, 1])
            with cols[0]:
                st.markdown(f"**{feed['mpName']}**")
                st.caption(feed.get("mpIntro", "")[:80])
            with cols[1]:
                update_time = WeWeClient.format_time(feed.get("syncTime"))
                st.caption(f"最后同步: {update_time}")
            with cols[2]:
                if st.button("同步", key=f"sync_{feed['id']}"):
                    try:
                        client.refresh_feed(feed["id"])
                        st.success("已触发同步")
                    except Exception as e:
                        st.error(f"同步失败: {e}")
            with cols[3]:
                if st.button("删除", key=f"del_{feed['id']}"):
                    try:
                        client.delete_feed(feed["id"])
                        st.success("已删除")
                        st.rerun()
                    except Exception as e:
                        st.error(f"删除失败: {e}")
            st.divider()

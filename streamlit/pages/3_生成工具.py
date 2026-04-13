import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

import streamlit as st
from lib.api_client import EduInsightClient

st.set_page_config(page_title="生成工具 - EduInsight", layout="wide")
st.title("生成工具")

api = EduInsightClient()

tab_topics, tab_plan = st.tabs(["研究主题生成", "竞赛方案生成"])

# --- Topics ---
with tab_topics:
    st.subheader("研究主题生成")
    st.caption("输入研究方向关键词，AI 会生成 3-5 个研究主题建议。")

    query = st.text_input("研究方向", placeholder="例如：AI赋能教学设计创新")

    if st.button("生成主题", disabled=not query, key="gen_topics"):
        with st.spinner("正在生成研究主题（可能需要 10-30 秒）..."):
            try:
                content = api.generate_topics(query)
                st.session_state["topics_result"] = content
            except Exception as e:
                st.error(f"生成失败: {e}")

    if "topics_result" in st.session_state:
        st.divider()
        st.markdown(st.session_state["topics_result"])

# --- Competition Plan ---
with tab_plan:
    st.subheader("竞赛方案生成")
    st.caption("输入竞赛主题和约束条件，AI 会生成一份结构化的教学竞赛方案。")

    plan_title = st.text_input("竞赛主题", placeholder="例如：AI赋能智慧课堂教学设计")

    col1, col2 = st.columns(2)
    with col1:
        edu_level = st.selectbox(
            "教育层次",
            ["高等教育", "基础教育", "职业教育", "其他"],
        )
    with col2:
        duration = st.text_input("授课时长", value="45分钟")

    if st.button("生成方案", disabled=not plan_title, key="gen_plan"):
        constraints = {"level": edu_level, "duration": duration}
        with st.spinner("正在生成竞赛方案（可能需要 30-60 秒）..."):
            try:
                content = api.generate_competition_plan(plan_title, constraints)
                st.session_state["plan_result"] = content
            except Exception as e:
                st.error(f"生成失败: {e}")

    if "plan_result" in st.session_state:
        st.divider()
        st.markdown(st.session_state["plan_result"])

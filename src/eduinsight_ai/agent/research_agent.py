from __future__ import annotations

import json
import logging
from typing import Protocol

from eduinsight_ai.config.llm import chat
from eduinsight_ai.domain.models import SearchFilters
from eduinsight_ai.output.render_md import render_competition_plan_markdown
from eduinsight_ai.rag.context_builder import build_context
from eduinsight_ai.rag.retriever import Retriever
from eduinsight_ai.shared.contracts import CitationRef

logger = logging.getLogger(__name__)

TOPICS_PROMPT = """\
你是一个教育研究专家。根据以下检索到的文献内容，提炼出与查询相关的研究主题。

查询: {query}

检索到的文献:
{context}

请用 JSON 格式返回:
{{
  "topics": [
    {{"title": "主题名称", "description": "简短描述", "relevance": "与查询的关联说明"}}
  ]
}}

如果没有检索到文献，请根据查询生成 3-5 个建议的研究主题。
只返回 JSON，不要其他内容。"""

PLAN_PROMPT = """\
你是一个教学竞赛专家。请根据以下信息生成一份教学竞赛方案。

主题: {title}
约束条件: {constraints}

参考文献:
{context}

请生成一份结构化的竞赛方案，包含：
1. 方案概述（200字以内）
2. 教学目标
3. 教学设计要点
4. 创新点
5. 预期效果

用 Markdown 格式返回。"""


class ResearchAgent(Protocol):
    def generate_topics(self, requirements: dict[str, object]) -> dict[str, object]: ...
    def generate_competition_plan(self, requirements: dict[str, object]) -> dict[str, object]: ...


class LLMResearchAgent:
    """LLM-backed research agent with retrieval-grounded generation."""

    def __init__(self, retriever: Retriever) -> None:
        self.retriever = retriever

    def generate_topics(self, requirements: dict[str, object]) -> dict[str, object]:
        query = str(requirements.get("query", "")).strip()
        filters_payload = requirements.get("filters") or {}
        filters = SearchFilters.model_validate(filters_payload)
        candidates = self.retriever.search(query=query, filters=filters, k=10) if query else []
        context = build_context(candidates) if candidates else "(无检索结果)"

        prompt = TOPICS_PROMPT.format(query=query or "教学研究", context=context)
        try:
            raw = chat(
                [{"role": "user", "content": prompt}],
                task="generation",
                response_format={"type": "json_object"},
            )
            data = json.loads(raw)
            return {
                "status": "ok",
                "topics": data.get("topics", []),
                "retrieved_candidates": len(candidates),
            }
        except Exception:
            logger.exception("Topic generation failed")
            return {
                "status": "error",
                "topics": [],
                "message": "LLM generation failed",
                "retrieved_candidates": len(candidates),
            }

    def generate_competition_plan(self, requirements: dict[str, object]) -> dict[str, object]:
        title = str(requirements.get("title", "教学竞赛方案"))
        constraints = json.dumps(requirements.get("constraints", {}), ensure_ascii=False)
        query = title
        filters = SearchFilters()
        candidates = self.retriever.search(query=query, filters=filters, k=10)
        context = build_context(candidates) if candidates else "(无检索结果)"

        prompt = PLAN_PROMPT.format(title=title, constraints=constraints, context=context)
        try:
            content = chat([{"role": "user", "content": prompt}], task="generation")
            return {"status": "ok", "content": content, "citations": []}
        except Exception:
            logger.exception("Competition plan generation failed")
            citations: list[CitationRef] = []
            content = render_competition_plan_markdown(
                title=title,
                overview="LLM generation failed. Please check llm_config.yaml.",
                citations=citations,
            )
            return {"status": "error", "content": content, "citations": []}


class StubResearchAgent:
    """Phase-1 contract-first agent stub."""

    def __init__(self, retriever: Retriever) -> None:
        self.retriever = retriever

    def generate_topics(self, requirements: dict[str, object]) -> dict[str, object]:
        query = str(requirements.get("query", "")).strip()
        filters_payload = requirements.get("filters") or {}
        filters = SearchFilters.model_validate(filters_payload)
        candidates = self.retriever.search(query=query, filters=filters, k=10) if query else []
        return {
            "status": "stub",
            "topics": [],
            "citations": [],
            "message": "Topic generation is scaffolded; retrieval-backed synthesis is TODO.",
            "retrieved_candidates": len(candidates),
        }

    def generate_competition_plan(self, requirements: dict[str, object]) -> dict[str, object]:
        citations: list[CitationRef] = []
        content = render_competition_plan_markdown(
            title=str(requirements.get("title", "Competition Plan (Stub)")),
            overview="Stub output. Replace with retrieval-grounded generation.",
            citations=citations,
        )
        return {"status": "stub", "content": content, "citations": []}

from __future__ import annotations

import json
import logging
from typing import Protocol

from eduinsight_ai.config.llm import chat
from eduinsight_ai.extraction.schema import CompetitionFit, TeachingExtractionV1

logger = logging.getLogger(__name__)

EXTRACTION_PROMPT = """\
你是一个教育研究文献分析专家。请从以下文章中提取结构化信息。

文章标题: {title}
文章内容:
{text}

请用 JSON 格式返回以下字段（所有文本用中文）:
{{
  "source": "wechat",
  "category": "教学方法|教学竞赛|教育政策|教师培训|课程设计|教育技术|other 之一",
  "domain_subject": ["涉及的学科领域"],
  "education_level": ["高等教育|基础教育|职业教育|其他"],
  "methods": ["涉及的教学方法"],
  "innovation": ["文章提到的创新点"],
  "evaluation": ["评价方式或成效"],
  "tags": ["关键标签"],
  "competition_fit": {{
    "is_fit": true/false,
    "reason": "是否适合用于教学竞赛的理由"
  }},
  "summary": "一句话摘要"
}}

只返回 JSON，不要其他内容。"""


class Extractor(Protocol):
    def extract(self, document_id: str, title: str, markdown_text: str) -> TeachingExtractionV1: ...


class LLMExtractor:
    """LLM-backed structured extraction using the configured provider."""

    def extract(self, document_id: str, title: str, markdown_text: str) -> TeachingExtractionV1:
        # Truncate to avoid token limits
        text = markdown_text[:6000]
        prompt = EXTRACTION_PROMPT.format(title=title, text=text)

        try:
            raw = chat(
                [{"role": "user", "content": prompt}],
                task="extraction",
                response_format={"type": "json_object"},
            )
            data = json.loads(raw)
        except Exception:
            logger.exception("LLM extraction failed for doc=%s, falling back to stub", document_id)
            return StubExtractor().extract(document_id, title, markdown_text)

        return TeachingExtractionV1(
            doc_id=document_id,
            source=data.get("source", "wechat"),
            title=title,
            category=data.get("category", "other"),
            domain_subject=data.get("domain_subject", []),
            education_level=data.get("education_level", []),
            methods=data.get("methods", []),
            innovation=data.get("innovation", []),
            evaluation=data.get("evaluation", []),
            tags=data.get("tags", []),
            competition_fit=CompetitionFit(
                is_fit=data.get("competition_fit", {}).get("is_fit", False),
                reason=data.get("competition_fit", {}).get("reason", ""),
            ),
            citations=[],
        )


class StubExtractor:
    """Placeholder extractor for when LLM is not configured."""

    def extract(self, document_id: str, title: str, markdown_text: str) -> TeachingExtractionV1:
        _ = markdown_text
        return TeachingExtractionV1(
            doc_id=document_id,
            source="other",
            title=title,
            category="other",
            competition_fit=CompetitionFit(
                is_fit=False,
                reason="Stub result; LLM extraction not connected yet.",
            ),
            citations=[],
        )

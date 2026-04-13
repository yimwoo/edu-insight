from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import dotenv
import yaml
from litellm import completion

dotenv.load_dotenv()

logger = logging.getLogger(__name__)

_CONFIG_PATH = Path("llm_config.yaml")
_config: dict[str, Any] | None = None


def reload_config() -> None:
    """Force reload config from disk (useful after editing llm_config.yaml)."""
    global _config
    _config = None


def _load_config() -> dict[str, Any]:
    global _config
    if _config is not None:
        return _config
    if _CONFIG_PATH.exists():
        _config = yaml.safe_load(_CONFIG_PATH.read_text(encoding="utf-8")) or {}
    else:
        _config = {}
    return _config


def get_model(task: str | None = None) -> str:
    cfg = _load_config()
    if task:
        models = cfg.get("models") or {}
        model = models.get(task)
        if model:
            return model
    return cfg.get("default_model", "openai/gpt-4o-mini")


def chat(
    messages: list[dict[str, str]],
    *,
    task: str | None = None,
    response_format: dict[str, Any] | None = None,
) -> str:
    """Send a chat completion request using the configured LLM provider."""
    cfg = _load_config()
    model = get_model(task)
    kwargs: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": cfg.get("temperature", 0.3),
        "max_tokens": cfg.get("max_tokens", 4096),
        "stream": True,
    }
    if response_format:
        kwargs["response_format"] = response_format

    logger.info("LLM request: model=%s task=%s", model, task)
    resp = completion(**kwargs)

    # Collect streaming chunks
    parts: list[str] = []
    for chunk in resp:
        delta = chunk.choices[0].delta.content
        if delta:
            parts.append(delta)
    content = "".join(parts)
    logger.info("LLM response: %d chars", len(content))
    return content


def chat_json(
    messages: list[dict[str, str]],
    *,
    task: str | None = None,
) -> dict[str, Any]:
    """Send a chat request and parse the response as JSON."""
    raw = chat(messages, task=task, response_format={"type": "json_object"})
    return json.loads(raw)

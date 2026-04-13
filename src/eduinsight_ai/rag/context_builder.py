from __future__ import annotations


def build_context(chunks: list[dict[str, object]], max_chars: int = 8_000) -> str:
    """
    Build compact grounded context from retrieved chunks.

    TODO:
    - add deterministic ordering and truncation policy by score/category recency.
    """
    lines: list[str] = []
    current = 0
    for item in chunks:
        text = str(item.get("text", "")).strip()
        chunk_id = item.get("chunk_id", "unknown")
        block = f"[chunk:{chunk_id}]\n{text}\n"
        if not text:
            continue
        if current + len(block) > max_chars:
            break
        lines.append(block)
        current += len(block)
    return "\n".join(lines)


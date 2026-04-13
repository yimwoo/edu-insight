from __future__ import annotations

from eduinsight_ai.shared.contracts import CitationRef


def render_competition_plan_markdown(
    title: str,
    overview: str,
    citations: list[CitationRef],
) -> str:
    lines = [
        f"# {title}",
        "",
        "## Overview",
        overview,
        "",
        "## Evidence & Citations",
    ]
    if not citations:
        lines.append("- No evidence attached yet (stub response).")
    else:
        for ref in citations:
            lines.append(f"- chunk `{ref.chunk_id}`: {ref.quote}")
    return "\n".join(lines)


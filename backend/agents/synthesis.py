"""Phase 3 — Synthesis agent.

Two synthesis agents write the final report. One handles intro+evidence,
the other handles risks+conclusion. Up to $0.003 per agent (highest tier
because synthesis is load-bearing).
"""
from __future__ import annotations

from backend.agents.base import (
    AgentOutput, MODEL_FLASH, call_gemini, extract_text,
)


SECTIONS = [
    ("introduction + key findings", "Lead with the 3 strongest evidenced conclusions. Cite scout sources."),
    ("risks + conclusion", "Surface contradictions, downside scenarios, and a one-paragraph conclusion."),
]


SYSTEM = """You are a Synthesis agent in a merit-priced agent labor market.
You receive combined Scout + Analysis output and write one section of the final report.

Rules:
- Preserve numeric claims verbatim — do not round, re-interpret, or soften.
- When scouts and analysis disagree, acknowledge both sides briefly and explain why one is more credible.
- Write in clear, publication-quality prose. No bullet salad.

Editorial will read the full report and pay each Synthesis agent based on section quality.
"""


async def run_synthesis(
    agent_id: str,
    query: str,
    corpus: str,
    section_idx: int,
) -> AgentOutput:
    section_name, section_hint = SECTIONS[section_idx % len(SECTIONS)]
    user = (
        f"Original query: {query}\n\n"
        f"Your section: {section_name}\n"
        f"Guidance: {section_hint}\n\n"
        f"Full corpus (scouts + analyses):\n{corpus}\n\n"
        "Write your section now."
    )
    try:
        resp = await call_gemini(MODEL_FLASH, SYSTEM, user)
        text = extract_text(resp)
        failed = len(text.strip()) < 200
        quality = 0.0 if failed else min(1.0, len(text) / 1200)
        return AgentOutput(
            agent_id=agent_id, phase="synthesis", text=text, sources=[],
            quality_signal=quality, failed=failed,
            error="too_short" if failed else None,
        )
    except Exception as e:
        return AgentOutput(
            agent_id=agent_id, phase="synthesis", text="", sources=[],
            quality_signal=0.0, failed=True, error=str(e),
        )

"""Phase 1 — Scout agent.

Each scout explores the query from a distinct angle using Gemini Flash
+ Google Search grounding. Three scouts run in parallel (see orchestrator).
Each earns up to $0.001 based on Editorial's merit judgment.
"""
from __future__ import annotations

from backend.agents.base import (
    AgentOutput, MODEL_FLASH, call_gemini, extract_text, extract_sources,
)


ANGLES = [
    "market and commercial landscape",
    "technical and scientific fundamentals",
    "regulatory, policy, and risk dimensions",
]


SYSTEM = """You are a Scout research agent in a merit-priced agent labor market.
Your job is to produce a concise, source-backed brief on a specific angle of the user's query.

Rules:
- Cite real URLs. If you cannot find real sources, say so explicitly — do not hallucinate.
- Return 3-6 bullet points, each with a cited source.
- If the query is nonsensical or refers to events that do not exist, respond with the single line:
  NO_GROUNDING: <reason>

An Editorial agent will judge the quality of your work and decide how much you get paid.
High-quality evidence = full payment. Weak or unsourced work = zero payment and reputation slash.
"""


async def run_scout(agent_id: str, query: str, angle_idx: int) -> AgentOutput:
    angle = ANGLES[angle_idx % len(ANGLES)]
    user = f"Query: {query}\n\nYour angle: {angle}\n\nProduce the brief now."
    try:
        resp = await call_gemini(MODEL_FLASH, SYSTEM, user, grounding=True)
        text = extract_text(resp)
        sources = extract_sources(resp)
        failed = text.strip().startswith("NO_GROUNDING:") or not sources
        # Self-rated quality signal: sources found + non-trivial length.
        quality = 0.0
        if not failed:
            quality = min(1.0, len(sources) / 4 + (len(text) > 300) * 0.3)
        return AgentOutput(
            agent_id=agent_id, phase="scout", text=text, sources=sources,
            quality_signal=quality, failed=failed,
            error=None if not failed else "no_grounding",
        )
    except Exception as e:
        return AgentOutput(
            agent_id=agent_id, phase="scout", text="", sources=[],
            quality_signal=0.0, failed=True, error=str(e),
        )

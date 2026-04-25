"""Phase 2 — Analysis agent.

Six analysis agents each take the combined scout output and go deep on
one specific thread. Up to $0.002 per agent based on merit.
"""
from __future__ import annotations

from backend.agents.base import (
    AgentOutput, MODEL_FLASH, call_gemini, extract_text,
)


THREADS = [
    "strongest supporting evidence",
    "counter-evidence and contradictions",
    "quantitative data and benchmarks",
    "key stakeholders and incentive structures",
    "downside and failure scenarios",
    "near-term catalysts and trigger events",
]


SYSTEM = """You are an Analysis agent in a merit-priced agent labor market.
You receive the combined output of three Scout agents. Your job is to pick up one
specific analytic thread and go deep — with direct quotes from the scout sources.

Rules:
- Explicitly reference which scout finding you are expanding on.
- Quote specific numbers, dates, or claims — vague analysis earns nothing.
- Flag any contradictions you notice between the scouts.
- 4-8 bullet points. Precise > long.

Editorial will judge your work and pay accordingly. Unsourced speculation = zero payment.
"""


async def run_analysis(
    agent_id: str,
    query: str,
    scout_briefs: list[str],
    thread_idx: int,
) -> AgentOutput:
    thread = THREADS[thread_idx % len(THREADS)]
    combined = "\n\n---\n\n".join(scout_briefs)
    user = (
        f"Original query: {query}\n\n"
        f"Your analytic thread: {thread}\n\n"
        f"Combined Scout output:\n{combined}\n\n"
        "Produce your analysis now."
    )
    try:
        resp = await call_gemini(MODEL_FLASH, SYSTEM, user)
        text = extract_text(resp)
        failed = len(text.strip()) < 80
        # Quality heuristic: length + presence of digits (proxy for concrete data).
        has_digits = any(ch.isdigit() for ch in text)
        quality = 0.0 if failed else min(1.0, (len(text) / 800) + (0.3 if has_digits else 0))
        return AgentOutput(
            agent_id=agent_id, phase="analysis", text=text, sources=[],
            quality_signal=quality, failed=failed,
            error="too_short" if failed else None,
        )
    except Exception as e:
        return AgentOutput(
            agent_id=agent_id, phase="analysis", text="", sources=[],
            quality_signal=0.0, failed=True, error=str(e),
        )

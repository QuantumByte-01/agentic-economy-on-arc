"""Shared Gemini client wiring for all agents.

Uses google-genai SDK (1.x) which supports GoogleSearch grounding on Gemini 2.5.
- Flash (gemini-2.5-flash) for scout/analysis/synthesis
- Flash also used for editorial (2.5-pro has lower free quota)
"""
from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass
from typing import Any, Optional

from google import genai
from google.genai import types

from backend.config import load_settings


MODEL_FLASH = "gemini-2.5-flash"
MODEL_PRO   = "gemini-2.5-pro"   # Editorial uses Pro for deep-think merit reasoning


_client: genai.Client | None = None


def _get_client() -> genai.Client:
    global _client
    if _client is not None:
        return _client
    settings = load_settings(strict=False)
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY missing; set it in .env")
    _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


@dataclass
class AgentOutput:
    agent_id: str
    phase: str
    text: str
    sources: list[str]
    quality_signal: float  # 0..1 self-rated; editorial will re-judge
    failed: bool = False
    error: Optional[str] = None


async def call_gemini(
    model_name: str,
    system: str,
    user: str,
    *,
    tools: Optional[list[Any]] = None,
    grounding: bool = False,
) -> Any:
    """Async wrapper around google-genai SDK (sync under the hood)."""
    client = _get_client()

    tool_list: list[Any] = list(tools or [])
    if grounding:
        tool_list.append(types.Tool(google_search=types.GoogleSearch()))

    config = types.GenerateContentConfig(
        system_instruction=system,
        tools=tool_list if tool_list else None,
    )

    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        None,
        lambda: client.models.generate_content(
            model=model_name,
            contents=user,
            config=config,
        ),
    )


def extract_text(resp: Any) -> str:
    try:
        return resp.text or ""
    except Exception:
        try:
            parts = resp.candidates[0].content.parts
            return "".join(getattr(p, "text", "") for p in parts)
        except Exception:
            return ""


def extract_sources(resp: Any) -> list[str]:
    """Pull grounding source URLs when available."""
    try:
        cand = resp.candidates[0]
        gm = getattr(cand, "grounding_metadata", None)
        if not gm:
            return []
        chunks = getattr(gm, "grounding_chunks", []) or []
        out = []
        for c in chunks:
            web = getattr(c, "web", None)
            if web and getattr(web, "uri", None):
                out.append(web.uri)
        return out
    except Exception:
        return []

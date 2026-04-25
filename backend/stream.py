"""SSE event hub. One-way server→client broadcast.

Uses asyncio.Queue per subscriber. The frontend subscribes via native
EventSource (see frontend/src/hooks/useSSE.js). SSE was chosen over
WebSockets because it is stdlib-only on the browser side, one-way, and
has no reconnect/lifecycle bugs under hackathon time pressure.
"""
from __future__ import annotations

import asyncio
import json
import time
from dataclasses import dataclass, field
from typing import AsyncIterator, Literal


EventKind = Literal[
    "run.started",
    "phase.started",
    "agent.started",
    "agent.completed",
    "agent.failed",
    "phase.completed",
    "editorial.verdict",
    "payment.sent",
    "reputation.updated",
    "run.completed",
    "run.refunded",
]


@dataclass
class Event:
    kind: EventKind
    run_id: str
    data: dict
    ts: float = field(default_factory=lambda: time.time())

    def as_sse(self) -> str:
        payload = {
            "kind": self.kind,
            "run_id": self.run_id,
            "ts": self.ts,
            "data": self.data,
        }
        return f"event: {self.kind}\ndata: {json.dumps(payload)}\n\n"


class EventBus:
    """Single-process pub/sub. Every subscriber gets every event."""

    def __init__(self) -> None:
        self._subscribers: list[asyncio.Queue[Event]] = []
        self._lock = asyncio.Lock()

    async def publish(self, event: Event) -> None:
        # Copy list so we don't mutate during iteration if subs come/go.
        async with self._lock:
            subs = list(self._subscribers)
        for q in subs:
            # Non-blocking put: if a subscriber is too slow we drop.
            try:
                q.put_nowait(event)
            except asyncio.QueueFull:
                pass

    async def subscribe(self) -> asyncio.Queue[Event]:
        q: asyncio.Queue[Event] = asyncio.Queue(maxsize=256)
        async with self._lock:
            self._subscribers.append(q)
        return q

    async def unsubscribe(self, q: asyncio.Queue[Event]) -> None:
        async with self._lock:
            if q in self._subscribers:
                self._subscribers.remove(q)

    async def stream(self) -> AsyncIterator[str]:
        """Yield SSE-formatted strings for a new subscriber."""
        q = await self.subscribe()
        try:
            # Keepalive ping on subscribe so the client sees something fast.
            yield ":ok\n\n"
            while True:
                try:
                    event = await asyncio.wait_for(q.get(), timeout=15.0)
                    yield event.as_sse()
                except asyncio.TimeoutError:
                    # SSE keepalive comment (ignored by EventSource)
                    yield ":keepalive\n\n"
        finally:
            await self.unsubscribe(q)


# Module-level singleton — the entire backend shares one bus.
bus = EventBus()

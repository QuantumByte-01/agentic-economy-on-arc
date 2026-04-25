import { useEffect, useState, useRef } from 'react'

/**
 * Subscribe to the backend SSE stream.
 * Returns an array of events, most recent last.
 * The backend emits every event as its own named SSE event; we listen to the
 * canonical set below. If you add new event kinds in backend/stream.py, add
 * them to the KINDS list here.
 */
const KINDS = [
  'run.started',
  'phase.started',
  'agent.started',
  'agent.completed',
  'agent.failed',
  'phase.completed',
  'editorial.verdict',
  'payment.sent',
  'reputation.updated',
  'run.completed',
  'run.refunded',
]

export function useSSE(url = '/api/stream') {
  const [events, setEvents] = useState([])
  const sourceRef = useRef(null)

  useEffect(() => {
    const es = new EventSource(url)
    sourceRef.current = es

    const handler = (e) => {
      try {
        const payload = JSON.parse(e.data)
        setEvents((prev) => [...prev, payload])
      } catch (err) {
        console.error('SSE parse error', err, e.data)
      }
    }

    for (const kind of KINDS) es.addEventListener(kind, handler)
    es.onerror = (err) => {
      // EventSource auto-reconnects; just log.
      console.warn('SSE error', err)
    }

    return () => {
      for (const kind of KINDS) es.removeEventListener(kind, handler)
      es.close()
      sourceRef.current = null
    }
  }, [url])

  return events
}

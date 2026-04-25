import React from 'react'

const LANES = [
  { phase: 'scout',     label: 'Scout',     n: 3, cap: '$0.001' },
  { phase: 'analysis',  label: 'Analysis',  n: 6, cap: '$0.002' },
  { phase: 'synthesis', label: 'Synthesis', n: 2, cap: '$0.003' },
  { phase: 'editorial', label: 'Editorial', n: 1, cap: 'fixed'  },
]

export default function PhaseBoard({ runView }) {
  const byPhase = {}
  if (runView) {
    for (const [id, a] of Object.entries(runView.agents || {})) {
      const ph = a.phase || 'unknown'
      ;(byPhase[ph] = byPhase[ph] || []).push({ id, ...a })
    }
  }
  const phases = runView?.phases || {}

  return (
    <div className="phase-board">
      {LANES.map(lane => {
        const ps = phases[lane.phase]?.state || 'idle'
        const agents = byPhase[lane.phase] || []
        return (
          <div key={lane.phase} className={`lane phase-${ps}`}>
            <div className="lane-header">
              <div className={`phase-dot ${ps}`} />
              <span className="lane-name">{lane.label}</span>
              <span className="lane-meta">×{lane.n} · {lane.cap}</span>
            </div>

            {agents.length === 0 && (
              <div className="lane-empty">
                {lane.phase === 'editorial' && ps !== 'idle'
                  ? 'Editorial · Gemini 2.5 Pro — merit payouts & ERC-8004'
                  : 'waiting…'}
              </div>
            )}

            {agents.map(a => (
              <div key={a.id} className={`agent-chip ${a.state || 'idle'}`}>
                <span className="chip-name">{a.id}</span>
                <span className="chip-val">
                  {a.state === 'running' ? (
                    <span className="chip-running-anim">
                      <span className="chip-dot" />
                      <span className="chip-dot" />
                      <span className="chip-dot" />
                    </span>
                  ) : a.paid != null ? (
                    a.paid === 0 ? '$0' : `$${a.paid.toFixed(4)}`
                  ) : a.state === 'failed' ? (
                    'FAIL'
                  ) : (
                    '—'
                  )}
                </span>
              </div>
            ))}
          </div>
        )
      })}
    </div>
  )
}

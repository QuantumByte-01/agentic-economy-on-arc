import React from 'react'

export default function ReputationPanel({ reputations, emptyHint }) {
  const rows = Object.values(reputations || {})
    .sort((a, b) => ((b.completed || 0) - (b.failed || 0)) - ((a.completed || 0) - (a.failed || 0)))

  if (!rows.length) {
    return <div className="rep-empty">{emptyHint || 'No reputation data yet. Run a query.'}</div>
  }

  return (
    <div className="rep-list">
      {rows.map(r => {
        const good = r.completed || 0
        const bad  = r.failed    || 0
        return (
          <div key={r.agent_id} className={`rep-row ${bad > 0 && good === 0 ? 'bad' : 'good'}`}>
            <span className="rep-name">{r.agent_id}</span>
            <span className="rep-scores">
              {good > 0 && <span className="rep-ok">✓{good}</span>}
              {bad  > 0 && <span className="rep-fail">✗{bad}</span>}
            </span>
          </div>
        )
      })}
    </div>
  )
}

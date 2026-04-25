import React from 'react'

const CFG = {
  pass:     { icon: '✓', label: 'PASS',     desc: 'All agents paid · escrow released · reputations updated on-chain' },
  partial:  { icon: '◑', label: 'PARTIAL',  desc: 'Differential payout — some agents paid zero, reputations slashed' },
  fail:     { icon: '✕', label: 'FAIL',     desc: 'Low quality detected · user fully refunded · agents slashed' },
  refunded: { icon: '↩', label: 'REFUNDED', desc: 'Pipeline failed · full deposit returned to user' },
  unknown:  { icon: '?', label: 'UNKNOWN',  desc: 'Run completed with unknown verdict' },
}

export default function VerdictBanner({ verdict }) {
  if (!verdict) return null
  const kind = (verdict.kind || 'unknown').toLowerCase()
  const cfg  = CFG[kind] || CFG.unknown
  const cls  = kind === 'pass' ? 'pass' : kind === 'partial' ? 'partial' : 'fail'
  return (
    <div className={`verdict ${cls}`}>
      <div className="verdict-icon">{cfg.icon}</div>
      <div>
        <div className="verdict-label">{cfg.label} — {cfg.desc}</div>
        {verdict.reason && <div className="verdict-reason">{verdict.reason}</div>}
      </div>
    </div>
  )
}

import React from 'react'

const ARC = 'https://explorer.arc-testnet.network/tx/'

export default function PaymentTicker({ payments }) {
  if (!payments.length) {
    return <div className="ticker-empty">No payments yet — run a query to start the flow.</div>
  }

  return (
    <div className="ticker-wrap">
      {[...payments].reverse().map((p, i) => {
        const amt = p.amount_dollars ?? 0
        const neg = amt < 0
        const zero = amt === 0
        const cls = neg ? 'neg' : zero ? 'zero' : 'pos'
        const label = neg
          ? `−$${Math.abs(amt).toFixed(4)}`
          : `$${amt.toFixed(4)}`
        return (
          <div className="tick" key={i}>
            <div className="tick-left">
              <div className="tick-agent">{p.agent_id}</div>
              <div className="tick-reason">{p.reason || '—'}</div>
            </div>
            <div className="tick-right">
              <span className={`tick-amt ${cls}`}>{label}</span>
              {p.tx_hash ? (
                <a className="tick-link" href={`${ARC}${p.tx_hash}`} target="_blank" rel="noreferrer" title={p.tx_hash}>
                  {p.tx_hash.slice(0, 8)}…
                </a>
              ) : (
                <span className="tick-pending">pending</span>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}

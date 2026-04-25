import React from 'react'

const ROWS = [
  { chain: 'Ethereum L1', cost: '~$2.50/tx', cls: 'bad',  note: '2500× the payout' },
  { chain: 'Polygon',     cost: '~$0.03/tx', cls: 'bad',  note: '30× the payout' },
  { chain: 'Base',        cost: '~$0.01/tx', cls: 'bad',  note: '10× the payout' },
  { chain: 'Arc',         cost: '~$0.0001',  cls: 'ok',   note: '0.1× — net positive ✓' },
]

export default function EconBox() {
  return (
    <div>
      <div style={{ fontSize: 11, color: 'var(--muted-2)', marginBottom: 10, lineHeight: 1.5 }}>
        At $0.001 per-agent merit payouts, gas fees on other chains exceed the payout value.
        Arc at ~$0.0001/tx is the only viable stack.
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
        {ROWS.map(r => (
          <div key={r.chain} style={{
            display: 'flex', justifyContent: 'space-between', alignItems: 'center',
            padding: '6px 10px', borderRadius: 6,
            background: r.cls === 'ok' ? 'var(--green-dim)' : 'var(--panel-3)',
            border: `1px solid ${r.cls === 'ok' ? 'rgba(34,197,94,0.2)' : 'var(--border)'}`,
          }}>
            <span style={{ fontSize: 11, color: r.cls === 'ok' ? 'var(--text)' : 'var(--muted-2)', fontWeight: r.cls === 'ok' ? 700 : 400 }}>
              {r.chain}
            </span>
            <div style={{ textAlign: 'right' }}>
              <span style={{
                fontFamily: 'var(--mono)', fontSize: 11, fontWeight: 700,
                color: r.cls === 'ok' ? 'var(--green)' : 'var(--red)',
              }}>{r.cost}</span>
              <span style={{ fontSize: 10, color: 'var(--muted)', display: 'block' }}>{r.note}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

import React from 'react'

export default function StatBar({ run, payments, isRunning }) {
  const deposit    = run?.deposit || 0
  const agentPays  = (payments || []).filter(p => p.agent_id !== 'user' && (p.amount_dollars || 0) > 0)
  const totalPaid  = agentPays.reduce((s, p) => s + (p.amount_dollars || 0), 0)
  const txOnChain  = (payments || []).filter(p => p.tx_hash).length
  const txTotal    = (payments || []).length
  const agents     = Object.values(run?.agents || {})
  const done       = agents.filter(a => a.state === 'done').length
  const failed     = agents.filter(a => a.state === 'failed').length
  const running    = agents.filter(a => a.state === 'running').length

  return (
    <div className="stat-grid">
      <div className="stat-card">
        <div className="stat-l">Deposit</div>
        <div className="stat-v">${deposit.toFixed(4)}</div>
        <div className="stat-sub">USDC escrow</div>
      </div>
      <div className="stat-card">
        <div className="stat-l">Paid Out</div>
        <div className={`stat-v ${totalPaid > 0 ? 'c-green' : ''}`}>
          ${totalPaid.toFixed(4)}
        </div>
        <div className="stat-sub">to agents</div>
      </div>
      <div className={`stat-card ${isRunning ? 'active' : ''}`}>
        <div className="stat-l">On-Chain Tx</div>
        <div className={`stat-v ${txOnChain > 0 ? 'c-blue' : ''}`}>
          {txOnChain || txTotal || 0}
        </div>
        <div className="stat-sub">{txOnChain > 0 ? 'Arc testnet' : 'pending Circle'}</div>
      </div>
      <div className="stat-card">
        <div className="stat-l">Agents</div>
        <div className="stat-v">
          <span className="c-green">{done}</span>
          {running > 0 && <span className="c-amber" style={{fontSize:16}}> +{running}</span>}
          {failed > 0  && <span className="c-red"   style={{fontSize:14, color:'var(--red)'}}> ✕{failed}</span>}
        </div>
        <div className="stat-sub">of 11 workers</div>
      </div>
    </div>
  )
}

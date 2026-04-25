import React, { useMemo, useState } from 'react'
import { useSSE } from './hooks/useSSE.js'
import QueryInput from './components/QueryInput.jsx'
import PhaseBoard from './components/PhaseBoard.jsx'
import PaymentTicker from './components/PaymentTicker.jsx'
import ReputationPanel from './components/ReputationPanel.jsx'
import StatBar from './components/StatBar.jsx'
import VerdictBanner from './components/VerdictBanner.jsx'
import EconBox from './components/EconBox.jsx'

export default function App() {
  const [currentRunId, setCurrentRunId] = useState(null)
  const events = useSSE('/api/stream')
  const view = useMemo(() => project(events), [events])

  const run = currentRunId ? view.runs[currentRunId] : null
  const verdict = currentRunId ? view.verdictsByRun[currentRunId] : null
  const runPayments = (view.payments || []).filter(p => p.run_id === currentRunId)
  const isRunning = run && !verdict
  const repThisRun = (currentRunId && view.reputationsByRun[currentRunId]) || {}

  return (
    <div className="app">
      {/* ── Left column ── */}
      <div className="main">

        {/* Header */}
        <div className="panel header">
          <div className="header-brand">
            <div className="header-orb">⬡</div>
            <h1 className="header-title">ArcResearch</h1>
          </div>
          <p className="header-tagline">
            The first merit-priced agent labor market — Editorial pays each agent
            what their contribution was worth, settled on-chain via Arc + USDC.
          </p>
          <div className="badge-row">
            <span className="badge b-arc">Arc L1</span>
            <span className="badge b-usdc">USDC Nanopayments</span>
            <span className="badge b-gemini">Gemini 2.5 (Flash + Pro)</span>
            <span className="badge b-x402">x402</span>
            <span className="badge">ERC-8004 Reputation</span>
            <span className="badge">Google Search Grounding</span>
          </div>
        </div>

        {/* Query */}
        <div className="panel">
          <div className="panel-label panel-label-row">
            <span>Research Query</span>
            {view.runOrder.length > 0 && (
              <div className="run-picker">
                <label htmlFor="run-pick" className="run-picker-l">View run</label>
                <select
                  id="run-pick"
                  className="run-select"
                  value={currentRunId || ''}
                  onChange={e => setCurrentRunId(e.target.value || null)}
                >
                  <option value="">This session — pick a run</option>
                  {view.runOrder.map((rid) => {
                    const q = (view.runs[rid] && view.runs[rid].query) || rid
                    const short = q.length > 40 ? `${q.slice(0, 40)}…` : q
                    return (
                      <option key={rid} value={rid}>{short}</option>
                    )
                  })}
                </select>
              </div>
            )}
          </div>
          <QueryInput onSubmitted={setCurrentRunId} />
          {verdict && (
            <div style={{ marginTop: 12 }}>
              <VerdictBanner verdict={verdict} />
            </div>
          )}
        </div>

        {/* Phase board */}
        <div className="panel">
          <div className="panel-label">
            Agent Pipeline
            <span style={{ fontWeight: 400, textTransform: 'none', letterSpacing: 0, color: 'var(--muted-2)', fontSize: 11 }}>
              — 4 phases · 11 Gemini agents · differential merit payout
            </span>
          </div>
          <PhaseBoard runView={run} />
        </div>

        {/* Payment ticker */}
        <div className="panel">
          <div className="panel-label">Payment Ticker — Arc Testnet USDC</div>
          <PaymentTicker payments={runPayments} />
        </div>

      </div>

      {/* ── Right column ── */}
      <div className="side">

        <div className="panel">
          <div className="panel-label">This Run</div>
          <StatBar run={run} payments={runPayments} isRunning={isRunning} />
        </div>

        <div className="panel">
          <div className="panel-label">Agent Reputation — this run (ERC-8004)</div>
          <ReputationPanel reputations={repThisRun} emptyHint={!currentRunId ? 'Start or select a run.' : 'No reputation events for this run yet.'} />
        </div>

        <div className="panel">
          <div className="panel-label">Why Arc?</div>
          <EconBox />
        </div>

      </div>
    </div>
  )
}

function project(events) {
  const runs = {}
  const payments = []
  const verdictsByRun = {}
  const reputationsByRun = {}
  const runOrder = []

  for (const ev of events) {
    const { kind, run_id, data, ts } = ev
    if (!runs[run_id]) {
      runs[run_id] = { run_id, query: '', phases: {}, agents: {}, deposit: 0 }
    }
    const run = runs[run_id]

    if (kind === 'run.started' && !runOrder.includes(run_id)) {
      runOrder.push(run_id)
    }

    switch (kind) {
      case 'run.started':
        run.query   = data.query
        run.deposit = data.deposit_dollars
        break
      case 'phase.started':
        run.phases[data.phase] = { state: 'running' }
        break
      case 'phase.completed':
        run.phases[data.phase] = { state: 'done' }
        break
      case 'agent.started':
        run.agents[data.agent_id] = {
          ...(run.agents[data.agent_id] || {}),
          phase: data.phase, state: 'running',
        }
        break
      case 'agent.completed':
        run.agents[data.agent_id] = {
          ...(run.agents[data.agent_id] || {}),
          phase: data.phase, state: 'done',
          quality: data.quality, sources: data.sources,
        }
        break
      case 'agent.failed':
        run.agents[data.agent_id] = {
          ...(run.agents[data.agent_id] || {}),
          phase: data.phase, state: 'failed', error: data.error,
        }
        break
      case 'payment.sent':
        payments.push({ ts, run_id, ...data })
        if (data.agent_id && run.agents[data.agent_id]) {
          run.agents[data.agent_id].paid = data.amount_dollars
        }
        break
      case 'reputation.updated': {
        if (!reputationsByRun[run_id]) reputationsByRun[run_id] = {}
        const cur = reputationsByRun[run_id][data.agent_id] || {
          agent_id: data.agent_id, completed: 0, failed: 0,
        }
        cur.completed += (data.completed || 0)
        cur.failed    += (data.failed    || 0)
        cur.tx_hash    = data.tx_hash
        reputationsByRun[run_id][data.agent_id] = cur
        break
      }
      case 'editorial.verdict':
      case 'run.completed':
      case 'run.refunded':
        verdictsByRun[run_id] = {
          kind:   data.verdict || kind.replace('run.', ''),
          reason: data.reason || data.note || '',
        }
        break
    }
  }
  return { runs, payments, reputationsByRun, verdictsByRun, runOrder }
}

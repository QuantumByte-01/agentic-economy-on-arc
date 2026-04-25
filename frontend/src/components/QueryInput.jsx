import React, { useState, useCallback } from 'react'

const PRESETS = [
  { label: '✓ PASS demo',    cls: 'p-pass',    query: 'Top 3 investment risks in EV battery supply chains' },
  { label: '◑ PARTIAL demo', cls: 'p-partial', query: 'Compare the 6 leading open-source Python web frameworks by benchmark' },
  { label: '✕ FAIL demo',    cls: 'p-fail',    query: 'Summarize the 2027 Mars colony SEC filing' },
]

const DEPOSIT = 0.05

export default function QueryInput({ onSubmitted }) {
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState(null)
  const [payGate, setPayGate] = useState(null)
  const [txProof, setTxProof] = useState('')
  const [pendingQuery, setPendingQuery] = useState('')

  const runRequest = useCallback(
    async (trimmed, xPayment) => {
      setErr(null)
      const headers = { 'Content-Type': 'application/json' }
      if (xPayment) headers['X-PAYMENT'] = xPayment
      const r = await fetch('/api/run', {
        method: 'POST',
        headers,
        body: JSON.stringify({ query: trimmed, deposit_dollars: DEPOSIT }),
      })
      if (r.status === 402) {
        const body = await r.json().catch(() => ({}))
        if (body.error === 'payment_invalid') {
          setErr('That payment proof was not accepted. Check the amount and that the tx is on Arc testnet, then try again.')
          return '402-invalid'
        }
        setPayGate({
          price_usdc: body.price_usdc,
          recipient: body.recipient,
          payment_ref: body.payment_ref,
        })
        setPendingQuery(trimmed)
        setTxProof('')
        return '402-need-pay'
      }
      if (!r.ok) {
        const t = await r.text()
        throw new Error(t || `HTTP ${r.status}`)
      }
      const { run_id } = await r.json()
      setPayGate(null)
      setTxProof('')
      setPendingQuery('')
      onSubmitted?.(run_id)
      return 'ok'
    },
    [onSubmitted],
  )

  const submit = async (q, withProof) => {
    const trimmed = (q || pendingQuery).trim()
    if (!trimmed || loading) return
    if (payGate && !withProof) {
      setErr('Use “Confirm payment & run” after you have a Circle / Arc tx id or transfer id.')
      return
    }
    if (payGate && withProof) {
      const p = (txProof || '').trim()
      if (!p) {
        setErr('Paste the transaction or transfer id from the Circle Developer Console first.')
        return
      }
    }
    setLoading(true)
    setErr(null)
    try {
      const proof = withProof && payGate ? (txProof || '').trim() : undefined
      const result = await runRequest(trimmed, proof)
      if (result === '402-need-pay') {
        // Stop spinner; user pays out-of-band then confirms.
        return
      }
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Request failed')
    } finally {
      setLoading(false)
    }
  }

  const copy = async (text) => {
    try {
      await navigator.clipboard.writeText(text)
    } catch {
      setErr('Could not copy to clipboard')
    }
  }

  return (
    <div className="query-section">
      {err && (
        <div className="query-error" role="alert">
          {err}
        </div>
      )}

      {payGate && (
        <div className="x402-gate" role="region" aria-label="x402 payment required">
          <div className="x402-title">Payment required (x402)</div>
          <p className="x402-help">
            Send <strong>{payGate.price_usdc} USDC</strong> on Arc to the treasury address, then paste the
            <strong> transaction id or hash</strong> from the Circle Developer Console and confirm below.
            Reference: <code className="x402-ref">{payGate.payment_ref}</code>
            <button type="button" className="linkish" onClick={() => copy(payGate.payment_ref)}>Copy ref</button>
          </p>
          <div className="x402-fields">
            <div className="x402-kv">
              <span className="x402-k">Recipient</span>
              <code className="x402-v">{payGate.recipient}</code>
              <button type="button" className="linkish" onClick={() => copy(payGate.recipient)}>Copy</button>
            </div>
            <label className="x402-kv" htmlFor="tx-proof">
              <span className="x402-k">X-PAYMENT (tx / transfer id)</span>
            </label>
            <input
              id="tx-proof"
              className="x402-tx-input"
              placeholder="Paste id from Circle after you pay…"
              value={txProof}
              onChange={e => setTxProof(e.target.value)}
            />
            <div className="x402-actions">
              <button
                type="button"
                className="run-btn"
                disabled={loading || !txProof.trim()}
                onClick={() => submit(pendingQuery, true)}
              >
                {loading ? 'Verifying…' : 'Confirm payment & run'}
              </button>
              <button
                type="button"
                className="preset-btn"
                onClick={() => { setPayGate(null); setErr(null) }}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="query-row">
        <input
          className="query-input"
          placeholder="Ask a research question…"
          value={query}
          onChange={e => setQuery(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && !payGate && submit(query, false)}
          disabled={loading || payGate}
        />
        <button
          className={`run-btn${loading ? ' busy' : ''}`}
          disabled={loading || !query.trim() || payGate}
          onClick={() => submit(query, false)}
        >
          {loading && !payGate ? 'Running…' : 'Deposit $0.05 & Run'}
        </button>
      </div>
      <div className="preset-row">
        {PRESETS.map(p => (
          <button
            key={p.label}
            className={`preset-btn ${p.cls}`}
            onClick={() => { setQuery(p.query); submit(p.query, false) }}
            disabled={loading || payGate}
          >
            {p.label}
          </button>
        ))}
      </div>
    </div>
  )
}

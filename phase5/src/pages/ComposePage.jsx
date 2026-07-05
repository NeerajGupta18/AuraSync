import { useState, useEffect, useRef } from 'react'
import { listPersonas, simulate } from '../api/client.js'
import FrictionMeter from '../components/FrictionMeter.jsx'
import AlertCard     from '../components/AlertCard.jsx'
import RewriteCard   from '../components/RewriteCard.jsx'
import Spinner       from '../components/Spinner.jsx'
import './ComposePage.css'

// ── One simulation turn in the conversation history ──
function SimCard({ turn, onContinue, onSendOptimised, isLatest }) {
  const [copied, setCopied] = useState(false)
  const [copiedOrig, setCopiedOrig] = useState(false)

  const copy = async (text, setter) => {
    await navigator.clipboard.writeText(text)
    setter(true); setTimeout(() => setter(false), 2000)
  }

  const sc = scoreColour(turn.result.friction_score)

  return (
    <div className={`sc ${isLatest ? 'sc--latest' : 'sc--past'}`}>
      {/* Turn header */}
      <div className="sc-header">
        <div className="sc-draft-wrap">
          <span className="sc-label">Draft</span>
          <span className="sc-draft-text">"{turn.draft}"</span>
          <button className="sc-copy-sm" onClick={() => copy(turn.draft, setCopiedOrig)} title="Copy original">
            {copiedOrig ? '✓' : '⎘'}
          </button>
        </div>
        <span className={`sc-score-badge sc-score-badge--${sc}`}>
          {turn.result.friction_score}/10 · {turn.result.friction_level}
        </span>
      </div>

      {/* Score bar */}
      <FrictionMeter
        score={turn.result.friction_score}
        level={turn.result.friction_level}
        recommendation={turn.result.send_recommendation}
      />

      {/* Predicted reaction */}
      <div className="sc-section">
        <div className="sc-section-label">Predicted reaction</div>
        <blockquote className="sc-reaction">"{turn.result.predicted_reaction}"</blockquote>
        <p className="sc-impact">{turn.result.emotional_impact}</p>
      </div>

      {/* Alerts */}
      {turn.result.alerts?.length > 0 && (
        <div className="sc-section">
          <div className="sc-section-label">
            Cognitive alerts
            <span className="sc-alert-badge">{turn.result.alerts.length}</span>
          </div>
          {turn.result.alerts.map((a, i) => <AlertCard key={i} alert={a} index={i} />)}
        </div>
      )}

      {/* Knowledge gaps */}
      {turn.result.knowledge_gap_flags?.length > 0 && (
        <div className="sc-section">
          <div className="sc-section-label">False belief flags</div>
          {turn.result.knowledge_gap_flags.map((g, i) => (
            <div key={i} className="sc-gap">⚠ {g}</div>
          ))}
        </div>
      )}

      {/* Rewrite */}
      <div className="sc-rewrite">
        <div className="sc-rewrite-header">
          <span className="sc-section-label">Suggested rewrite</span>
          <button className="btn btn-primary sc-copy-btn" onClick={() => copy(turn.result.rewritten_message, setCopied)}>
            {copied ? '✓ Copied!' : 'Copy message'}
          </button>
        </div>
        <div className="sc-rewrite-box">
          <p className="sc-rewrite-text">{turn.result.rewritten_message}</p>
        </div>
        {turn.result.rewrite_explanation && (
          <p className="sc-rewrite-exp">{turn.result.rewrite_explanation}</p>
        )}
      </div>

      {/* Continue actions — only on latest */}
      {isLatest && (
        <div className="sc-actions">
          <button className="btn sc-continue-btn" onClick={() => onContinue(turn.result.rewritten_message)}>
            ✏ Tweak this rewrite
          </button>
          <button className="btn sc-continue-btn" onClick={() => onContinue('')}>
            ➕ Try a different message
          </button>
          {turn.result.send_recommendation === 'send' && (
            <div className="sc-send-ok">✓ Looks good to send!</div>
          )}
        </div>
      )}
    </div>
  )
}

export default function ComposePage() {
  const [personas,  setPersonas]  = useState([])
  const [recipient, setRecipient] = useState('')
  const [draft,     setDraft]     = useState('')
  const [ctx,       setCtx]       = useState('')
  const [showCtx,   setShowCtx]   = useState(false)
  const [loading,   setLoading]   = useState(false)
  const [history,   setHistory]   = useState([])   // array of {draft, result}
  const [error,     setError]     = useState('')
  const [pLoading,  setPLoading]  = useState(true)
  const bottomRef = useRef(null)

  useEffect(() => {
    listPersonas()
      .then(d => { setPersonas(d); if (d.length) setRecipient(d[0].recipient_name) })
      .catch(e => setError('Cannot reach backend. Is Phase 4 running? ' + e.message))
      .finally(() => setPLoading(false))
  }, [])

  useEffect(() => {
    if (history.length > 0) {
      setTimeout(() => bottomRef.current?.scrollIntoView({ behavior:'smooth' }), 100)
    }
  }, [history, loading])

  const check = async () => {
    if (!draft.trim()) { setError('Please type a draft message.'); return }
    if (!recipient)    { setError('Please select a recipient.'); return }
    setError(''); setLoading(true)
    try {
      const res = await simulate(draft, recipient, ctx)
      setHistory(h => [...h, { draft, result: res }])
      setDraft('')
    } catch (e) {
      setError('Simulation failed: ' + e.message)
    } finally {
      setLoading(false)
    }
  }

  const handleContinue = (prefill) => {
    setDraft(prefill)
    setTimeout(() => document.querySelector('.cp-textarea')?.focus(), 50)
  }

  const resetAll = () => {
    setHistory([]); setDraft(''); setCtx(''); setError(''); setShowCtx(false)
  }

  const words  = draft.trim().split(/\s+/).filter(Boolean).length
  const sel    = personas.find(p => p.recipient_name === recipient)

  return (
    <div className="cp">
      {/* ── Sticky header ── */}
      <div className="cp-sticky-header">
        <div className="cp-header-left">
          <h2 className="cp-title">Compose</h2>
          {sel && (
            <div className="cp-recipient-tag">
              <div className="cp-rec-av">{ini(sel.recipient_name)}</div>
              <span className="cp-rec-name">{sel.recipient_name}</span>
              <span className={`pill pill-${confCls(sel.confidence)}`}>{sel.confidence}</span>
            </div>
          )}
        </div>
        <div className="cp-header-right">
          {history.length > 0 && (
            <button className="btn" onClick={resetAll} style={{fontSize:'0.8125rem', height:32}}>
              New conversation
            </button>
          )}
          {pLoading ? null : personas.length > 0 ? (
            <select className="select cp-rec-select" value={recipient}
              onChange={e => { setRecipient(e.target.value); setHistory([]); setDraft('') }}>
              {personas.map(p => (
                <option key={p.recipient_name} value={p.recipient_name}>{p.recipient_name}</option>
              ))}
            </select>
          ) : (
            <a href="/upload" className="btn" style={{fontSize:'0.8125rem'}}>Upload a chat first</a>
          )}
        </div>
      </div>

      {/* ── Persona summary bar ── */}
      {sel && (
        <div className="cp-persona-bar">
          <span className="cp-pb-label">Persona</span>
          <span className="cp-pb-sum">{sel.one_line_summary}</span>
        </div>
      )}

      {/* ── Conversation history ── */}
      {history.length > 0 && (
        <div className="cp-history">
          {history.map((turn, i) => (
            <SimCard
              key={i} turn={turn}
              isLatest={i === history.length - 1}
              onContinue={handleContinue}
            />
          ))}
          <div ref={bottomRef} />
        </div>
      )}

      {/* ── Loading ── */}
      {loading && (
        <div className="cp-loading card">
          <Spinner label="Running Theory of Mind simulation…" />
          <div className="cp-ls-wrap">
            <div className="cp-ls cp-ls--done">✓ Persona loaded</div>
            <div className="cp-ls cp-ls--active">⟳ Simulating recipient perspective…</div>
            <div className="cp-ls cp-ls--pending">◦ Generating friction report</div>
          </div>
        </div>
      )}

      {/* ── Empty state ── */}
      {!loading && history.length === 0 && (
        <div className="cp-empty-state">
          <div className="cp-empty-icon">✦</div>
          <p>Type a message below and click Check Aura to see how it lands.</p>
        </div>
      )}

      {error && <div className="banner-error" style={{margin:'0 2rem 1rem'}}>{error}</div>}

      {/* ── Draft input — always visible at bottom ── */}
      <div className="cp-composer">
        <div className="cp-composer-inner">
          <textarea className="textarea cp-textarea"
            placeholder={history.length > 0 ? 'Try a different message or tweak the rewrite…' : 'Type the message you want to send…'}
            value={draft}
            onChange={e => setDraft(e.target.value)}
            onKeyDown={e => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) check() }}
            rows={3}
          />
          <div className="cp-composer-footer">
            <div className="cp-composer-left">
              <button className="cp-ctx-toggle" onClick={() => setShowCtx(v => !v)}>
                {showCtx ? '− context' : '+ context'}
              </button>
              {showCtx && (
                <input className="input cp-ctx-input"
                  placeholder="Extra context for the AI…"
                  value={ctx} onChange={e => setCtx(e.target.value)} />
              )}
              <span className="cp-wc">{words}w · ⌘↵ to send</span>
            </div>
            <button className="btn btn-primary cp-send-btn"
              onClick={check}
              disabled={loading || !draft.trim() || personas.length === 0}>
              {loading ? '…' : '✦ Check Aura'}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

const ini      = n => n.replace(/[^\w\s]/g,'').trim().split(/\s+/).map(w=>w[0]).join('').slice(0,2).toUpperCase()||'?'
const confCls  = c => ({ high:'teal', medium:'amber', low:'coral' }[c]||'amber')
const scoreColour = s => s>=8?'red':s>=6?'coral':s>=4?'amber':s>=2?'teal':'green'

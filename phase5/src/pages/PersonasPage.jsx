import { useState, useEffect } from 'react'
import { listPersonas, getPersona, deletePersona } from '../api/client.js'
import Spinner from '../components/Spinner.jsx'
import './PersonasPage.css'

export default function PersonasPage() {
  const [personas, setPersonas] = useState([])
  const [loading,  setLoading]  = useState(true)
  const [error,    setError]    = useState('')
  const [expanded, setExpanded] = useState(null)
  const [full,     setFull]     = useState({})
  const [deleting, setDeleting] = useState(null)

  useEffect(() => {
    listPersonas()
      .then(setPersonas)
      .catch(() => setError('Could not reach backend. Is Phase 4 running?'))
      .finally(() => setLoading(false))
  }, [])

  const toggle = async (name) => {
    if (expanded === name) { setExpanded(null); return }
    setExpanded(name)
    if (!full[name]) {
      try {
        const p = await getPersona(name)
        setFull(f => ({ ...f, [name]: p }))
      } catch (e) { console.error(e) }
    }
  }

  const del = async (name) => {
    if (!window.confirm(`Delete persona for "${name}"?`)) return
    setDeleting(name)
    try {
      await deletePersona(name)
      setPersonas(p => p.filter(x => x.recipient_name !== name))
      if (expanded === name) setExpanded(null)
    } catch (e) { setError(e.message) }
    finally { setDeleting(null) }
  }

  if (loading) return <Spinner label="Loading personas…" />

  return (
    <div className="pp">
      <div className="page-header">
        <h1>Personas</h1>
        <p>Cognitive Persona Cards extracted from your chat exports.</p>
      </div>

      {error && <div className="banner-error">{error}</div>}

      {!error && personas.length === 0 && (
        <div className="pp-empty card">
          <div className="pp-empty-icon">🧠</div>
          <h3>No personas yet</h3>
          <p>Upload a WhatsApp chat to create your first Persona Card.</p>
          <a className="btn btn-primary" href="/upload" style={{marginTop:'1rem'}}>Upload a chat →</a>
        </div>
      )}

      <div className="pp-list">
        {personas.map(p => {
          const detail = full[p.recipient_name]
          const isOpen = expanded === p.recipient_name
          return (
            <div key={p.recipient_name} className={`pp-card card ${isOpen ? 'pp-card--open' : ''}`}>

              {/* ── Header ── */}
              <div className="pp-header" onClick={() => toggle(p.recipient_name)} role="button">
                <div className="pp-av">{ini(p.recipient_name)}</div>
                <div className="pp-info">
                  <span className="pp-name">{p.recipient_name}</span>
                  <span className="pp-sum">{p.one_line_summary}</span>
                </div>
                <div className="pp-badges">
                  <span className={`pill pill-${fmtCls(p.formality_level)}`}>
                    {p.formality_level?.replace('_',' ')}
                  </span>
                  <span className={`pill pill-${confCls(p.confidence)}`}>{p.confidence} confidence</span>
                  <span className="pp-msgs">{p.source_message_count} msgs</span>
                </div>
                <span className="pp-chev">{isOpen ? '▲' : '▼'}</span>
              </div>

              {/* ── Expanded detail — mirrors terminal output style ── */}
              {isOpen && (
                <div className="pp-detail">
                  {!detail ? (
                    <Spinner label="Loading full persona…" />
                  ) : (
                    <>
                      {/* Summary row */}
                      <div className="pp-summary-row">
                        <div className="pp-stat-row">
                          <div className="pp-stat">
                            <span className="pp-stat-label">Formality</span>
                            <span className="pp-stat-val">{detail.formality?.level?.replace('_',' ')}</span>
                          </div>
                          <div className="pp-stat">
                            <span className="pp-stat-label">Emoji</span>
                            <span className="pp-stat-val">{detail.formality?.uses_emoji ? 'yes' : 'no'}</span>
                          </div>
                          <div className="pp-stat">
                            <span className="pp-stat-label">Slang</span>
                            <span className="pp-stat-val">{detail.formality?.uses_slang ? 'yes' : 'no'}</span>
                          </div>
                          <div className="pp-stat">
                            <span className="pp-stat-label">Msg length</span>
                            <span className="pp-stat-val">{detail.formality?.avg_message_length}</span>
                          </div>
                          {detail.formality?.preferred_greeting && (
                            <div className="pp-stat">
                              <span className="pp-stat-label">Greeting</span>
                              <span className="pp-stat-val">"{detail.formality.preferred_greeting}"</span>
                            </div>
                          )}
                        </div>
                      </div>

                      {/* Interests */}
                      {detail.interests?.primary_interests?.length > 0 && (
                        <div className="pp-section">
                          <div className="pp-section-label">Interests</div>
                          <div className="pp-tags">
                            {detail.interests.primary_interests.map((t,i) => (
                              <span key={i} className="pp-tag">{t}</span>
                            ))}
                          </div>
                          {detail.interests.academic_or_work_context && (
                            <p className="pp-section-text">{detail.interests.academic_or_work_context}</p>
                          )}
                        </div>
                      )}

                      {/* Emotional profile */}
                      <div className="pp-emo-grid">
                        <div className="pp-emo-col">
                          <div className="pp-section-label pp-section-label--stress">Stressors</div>
                          {detail.emotional?.known_stressors?.map((s,i) => (
                            <div key={i} className="pp-emo-item pp-emo-item--stress">• {s}</div>
                          ))}
                        </div>
                        <div className="pp-emo-col">
                          <div className="pp-section-label pp-section-label--positive">Positive triggers</div>
                          {detail.emotional?.positive_triggers?.map((s,i) => (
                            <div key={i} className="pp-emo-item pp-emo-item--positive">• {s}</div>
                          ))}
                        </div>
                      </div>

                      {detail.emotional?.current_mood_context && (
                        <div className="pp-mood">
                          <span className="pp-mood-label">Current mood</span>
                          <span className="pp-mood-text">{detail.emotional.current_mood_context}</span>
                        </div>
                      )}

                      {/* Do / Don't */}
                      <div className="pp-dodo-grid">
                        <div>
                          <div className="pp-section-label pp-section-label--do">Do</div>
                          {detail.dos?.map((d,i) => (
                            <div key={i} className="pp-do-item">+ {d}</div>
                          ))}
                        </div>
                        <div>
                          <div className="pp-section-label pp-section-label--dont">Avoid</div>
                          {detail.donts?.map((d,i) => (
                            <div key={i} className="pp-dont-item">− {d}</div>
                          ))}
                        </div>
                      </div>

                      {/* Knowledge gaps */}
                      {detail.knowledge?.potential_knowledge_gaps?.length > 0 && (
                        <div className="pp-section">
                          <div className="pp-section-label pp-section-label--warn">False belief flags</div>
                          {detail.knowledge.potential_knowledge_gaps.map((g,i) => (
                            <div key={i} className="pp-gap-item">⚠ {g}</div>
                          ))}
                        </div>
                      )}

                      {/* Footer */}
                      <div className="pp-footer">
                        <span className="pp-date">Generated {new Date(p.generated_at).toLocaleDateString()}</span>
                        <button className="btn btn-danger" style={{height:30, fontSize:'0.8125rem'}}
                          onClick={() => del(p.recipient_name)}
                          disabled={deleting === p.recipient_name}>
                          {deleting === p.recipient_name ? 'Deleting…' : 'Delete persona'}
                        </button>
                      </div>
                    </>
                  )}
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

const ini     = n => n.replace(/[^\w\s]/g,'').trim().split(/\s+/).map(w=>w[0]).join('').slice(0,2).toUpperCase() || '?'
const fmtCls  = f => ({ casual:'teal', very_casual:'teal', neutral:'purple', formal:'coral', very_formal:'coral' }[f] || 'purple')
const confCls = c => ({ high:'teal', medium:'amber', low:'coral' }[c] || 'amber')

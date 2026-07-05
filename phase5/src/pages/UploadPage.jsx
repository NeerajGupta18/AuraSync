import { useState, useRef } from 'react'
import { uploadChat } from '../api/client.js'
import './UploadPage.css'

export default function UploadPage() {
  const [file,    setFile]    = useState(null)
  const [alias,   setAlias]   = useState('You')
  const [recName, setRecName] = useState('')
  const [drag,    setDrag]    = useState(false)
  const [loading, setLoading] = useState(false)
  const [result,  setResult]  = useState(null)
  const [error,   setError]   = useState('')
  const [step,    setStep]    = useState(0) // 0=idle 1=parsing 2=extracting 3=saving
  const inputRef = useRef(null)

  const pick = (f) => {
    if (!f?.name.endsWith('.txt')) { setError('Only WhatsApp .txt exports are supported.'); return }
    setFile(f); setError(''); setResult(null)
  }

  const upload = async () => {
    if (!file) { setError('Please select a .txt file first.'); return }
    setError(''); setResult(null); setLoading(true); setStep(1)
    try {
      setTimeout(() => setStep(2), 800)
      setTimeout(() => setStep(3), 3000)
      const res = await uploadChat(file, alias, recName)
      setResult(res); setStep(0)
    } catch (e) { setError(e.message); setStep(0) }
    finally { setLoading(false) }
  }

  const reset = () => { setFile(null); setResult(null); setError(''); setAlias('You'); setRecName(''); setStep(0) }

  return (
    <div className="up">
      <div className="page-header">
        <h1>Upload chat</h1>
        <p>Export a WhatsApp chat as .txt and upload it to build a Cognitive Persona Card.</p>
      </div>

      {/* Export guide */}
      <div className="up-guide card">
        <div className="up-guide-title">How to export from WhatsApp</div>
        <ol className="up-guide-steps">
          <li>Open any WhatsApp chat on your phone</li>
          <li>Tap the contact name at the top</li>
          <li>Scroll down and tap <strong>Export chat</strong></li>
          <li>Choose <strong>Without media</strong></li>
          <li>AirDrop or save the .txt file to your Mac</li>
        </ol>
      </div>

      {/* Drop zone */}
      {!result && (
        <div
          className={`up-drop ${drag ? 'up-drop--active' : ''} ${file ? 'up-drop--filled' : ''}`}
          onDragOver={e => { e.preventDefault(); setDrag(true) }}
          onDragLeave={() => setDrag(false)}
          onDrop={e => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files[0]) }}
          onClick={() => !file && inputRef.current?.click()}
          role="button"
        >
          <input ref={inputRef} type="file" accept=".txt" style={{ display:'none' }}
            onChange={e => pick(e.target.files[0])} />

          {file ? (
            <div className="up-file-row">
              <div className="up-file-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                  <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8l-6-6z" stroke="var(--purple)" strokeWidth="1.5" strokeLinejoin="round"/>
                  <path d="M14 2v6h6" stroke="var(--purple)" strokeWidth="1.5"/>
                  <path d="M8 13h8M8 17h5" stroke="var(--purple)" strokeWidth="1.5" strokeLinecap="round"/>
                </svg>
              </div>
              <div className="up-file-info">
                <span className="up-file-name">{file.name}</span>
                <span className="up-file-size">{(file.size/1024).toFixed(1)} KB</span>
              </div>
              <button className="btn" style={{ marginLeft:'auto', height:30, fontSize:'0.8125rem' }}
                onClick={e => { e.stopPropagation(); reset() }}>
                Remove
              </button>
            </div>
          ) : (
            <div className="up-prompt">
              <div className="up-drop-icon">
                <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
                  <path d="M16 4v16M10 10l6-6 6 6" stroke="rgba(139,92,246,0.6)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <path d="M5 22v3a2 2 0 002 2h18a2 2 0 002-2v-3" stroke="rgba(139,92,246,0.4)" strokeWidth="2" strokeLinecap="round"/>
                </svg>
              </div>
              <span className="up-prompt-main">Drop your .txt file here</span>
              <span className="up-prompt-sub">or click to browse</span>
            </div>
          )}
        </div>
      )}

      {/* Options */}
      {file && !result && !loading && (
        <div className="up-options card">
          <div className="up-options-row">
            <div className="up-opt-field">
              <label className="field-label">Your sender name</label>
              <input className="input" placeholder="You" value={alias} onChange={e => setAlias(e.target.value)} />
              <span className="field-hint">How you appear in the export (usually "You")</span>
            </div>
            <div className="up-opt-field">
              <label className="field-label">Recipient name override</label>
              <input className="input" placeholder="Auto-detected" value={recName} onChange={e => setRecName(e.target.value)} />
              <span className="field-hint">Leave blank to auto-detect from the file</span>
            </div>
          </div>
        </div>
      )}

      {error && <div className="banner-error">{error}</div>}

      {/* Upload button */}
      {file && !result && !loading && (
        <button className="btn btn-primary up-btn" onClick={upload}>
          ✦ Extract Persona Card
        </button>
      )}

      {/* Loading steps */}
      {loading && (
        <div className="up-loading card">
          <div className="up-loading-title">Building Persona Card…</div>
          <div className="up-steps">
            {[
              [1, 'Parsing chat messages'],
              [2, 'Extracting persona via AI (this takes ~15s)'],
              [3, 'Saving Persona Card'],
            ].map(([s, label]) => (
              <div key={s} className={`up-step ${step >= s ? 'up-step--active' : ''} ${step > s ? 'up-step--done' : ''}`}>
                <span className="up-step-icon">{step > s ? '✓' : step === s ? '⟳' : '◦'}</span>
                <span>{label}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Success */}
      {result && (
        <div className="up-result card-glow">
          <div className="up-result-header">
            <div className="up-result-check">✓</div>
            <div>
              <div className="up-result-title">Persona Card created!</div>
              <div className="up-result-sub">{result.message}</div>
            </div>
          </div>
          <div className="up-result-stats">
            {[
              ['Recipient',           result.recipient_name],
              ['Confidence',          result.confidence],
              ['Messages analysed',   result.source_message_count],
            ].map(([label, val]) => (
              <div key={label} className="up-stat">
                <span className="up-stat-label">{label}</span>
                <span className="up-stat-val">{val}</span>
              </div>
            ))}
          </div>
          <p className="up-result-summary">"{result.one_line_summary}"</p>
          <div className="up-result-actions">
            <a className="btn btn-primary" href="/compose">Go to Compose →</a>
            <button className="btn" onClick={reset}>Upload another</button>
          </div>
        </div>
      )}
    </div>
  )
}

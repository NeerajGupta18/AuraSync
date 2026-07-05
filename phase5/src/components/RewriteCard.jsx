import { useState } from 'react'
import './RewriteCard.css'

export default function RewriteCard({ original, rewritten, explanation }) {
  const [copied, setCopied] = useState(false)
  const copy = async () => {
    await navigator.clipboard.writeText(rewritten)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }
  return (
    <div className="rw card-glow">
      <div className="rw-header">
        <span className="rw-title">✨ Suggested rewrite</span>
        <button className="btn btn-primary rw-copy" onClick={copy}>
          {copied ? '✓ Copied!' : 'Copy message'}
        </button>
      </div>
      <div className="rw-compare">
        <div className="rw-pane rw-before">
          <div className="rw-label rw-label--before">Original</div>
          <p className="rw-text">{original}</p>
        </div>
        <div className="rw-arrow">→</div>
        <div className="rw-pane rw-after">
          <div className="rw-label rw-label--after">Optimised</div>
          <p className="rw-text rw-text--after">{rewritten}</p>
        </div>
      </div>
      {explanation && <p className="rw-exp">{explanation}</p>}
    </div>
  )
}

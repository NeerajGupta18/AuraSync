import './AlertCard.css'
const SCLS = { high: 'red', medium: 'amber', low: 'teal' }
const ICONS = { urgency:'⏱', tone:'💬', assumption:'🧩', knowledge_gap:'🔍', emotional_trigger:'⚡' }

export default function AlertCard({ alert, index }) {
  const s = SCLS[alert.severity] || 'amber'
  return (
    <div className={`ac ac--${s}`}>
      <div className="ac-header">
        <span className="ac-idx">{index + 1}</span>
        <span className="ac-icon">{ICONS[alert.alert_type] || '⚠'}</span>
        <span className="ac-type">{alert.alert_type.replace(/_/g, ' ')}</span>
        <span className={`pill pill-${s} ac-sev`}>{alert.severity}</span>
      </div>
      {alert.phrase_flagged && (
        <div className="ac-phrase">
          <span className="ac-phrase-label">Flagged</span>
          <code className="ac-phrase-val">"{alert.phrase_flagged}"</code>
        </div>
      )}
      <p className="ac-why">{alert.explanation}</p>
      {alert.suggestion && (
        <div className="ac-fix">
          <span className="ac-fix-label">Try</span>
          <span className="ac-fix-val">"{alert.suggestion}"</span>
        </div>
      )}
    </div>
  )
}

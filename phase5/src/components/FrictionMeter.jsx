import './FrictionMeter.css'

const COLOURS = { none:'green', low:'teal', medium:'amber', high:'coral', critical:'red' }
const RECS    = { send:['Send it','green'], revise:['Revise first','amber'], reconsider:['Reconsider','red'] }

export default function FrictionMeter({ score, level, recommendation }) {
  const col   = COLOURS[level] || 'amber'
  const [rl, rc] = RECS[recommendation] || RECS.revise
  const pct   = (score / 10) * 100

  return (
    <div className="fm">
      <div className="fm-top">
        <div className="fm-score-wrap">
          <span className={`fm-score fm-score--${col}`}>{score}</span>
          <span className="fm-denom">/10</span>
          <span className={`pill pill-${col}`} style={{ marginLeft: 8, textTransform: 'capitalize' }}>{level}</span>
        </div>
        <span className={`pill pill-${rc}`}>{rl}</span>
      </div>
      <div className="fm-track">
        <div className={`fm-fill fm-fill--${col}`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  )
}

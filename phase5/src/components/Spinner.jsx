import './Spinner.css'
export default function Spinner({ label = 'Loading…' }) {
  return (
    <div className="spin-wrap">
      <div className="spin-ring" />
      {label && <span className="spin-label">{label}</span>}
    </div>
  )
}

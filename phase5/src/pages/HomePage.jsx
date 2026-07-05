import { useNavigate } from 'react-router-dom'
import './HomePage.css'

const steps = [
  { n:'01', title:'Upload a chat',      desc:'Export a WhatsApp chat as .txt. AuraSync parses it and builds a Cognitive Persona Card.', colour:'purple' },
  { n:'02', title:'Write your message', desc:'Go to Compose, pick your recipient, and type your draft. No manual context needed.',      colour:'teal'   },
  { n:'03', title:'Check Aura',         desc:'Click Check Aura. The AI inhabits your recipient\'s mind and flags every friction point.', colour:'amber'  },
  { n:'04', title:'Send with confidence',desc:'Copy the optimised rewrite and send. Watch friction disappear.',                         colour:'green'  },
]

const stats = [
  { val:'Theory', label:'of Mind AI'         },
  { val:'RAG',    label:'retrieval pipeline' },
  { val:'5',      label:'phase architecture' },
]

export default function HomePage() {
  const navigate = useNavigate()
  return (
    <div className="home">
      {/* ── Full-width Hero ── */}
      <section className="hero">
        <div className="hero-inner">
          <div className="hero-badge pill pill-purple">AI-powered messaging assistant</div>
          <h1 className="hero-h1">
            <span className="hero-wordmark">AuraSync</span>
            <span className="hero-tagline-block">
              Know how your <span className="hero-grad">message lands</span><br />
              before you send it.
            </span>
          </h1>
          <p className="hero-sub">
            AuraSync uses Theory of Mind AI to simulate how your recipient will react to your
            message — detecting tone issues, false assumptions, and emotional triggers in real time.
          </p>
          <div className="hero-btns">
            <button className="btn btn-primary hero-cta" onClick={() => navigate('/compose')}>
              Start composing →
            </button>
            <button className="btn hero-sec" onClick={() => navigate('/upload')}>
              Upload a chat first
            </button>
          </div>
          <div className="hero-stats">
            {stats.map(s => (
              <div key={s.label} className="hero-stat">
                <span className="hero-stat-val">{s.val}</span>
                <span className="hero-stat-label">{s.label}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── How it works ── */}
      <section className="section">
        <div className="section-inner">
          <div className="section-divider">
            <div className="section-divider-line" />
            <span className="section-divider-text">How it works</span>
            <div className="section-divider-line" />
          </div>
          <div className="steps-grid">
            {steps.map(s => (
              <div key={s.n} className={`step-card card step-card--${s.colour}`}>
                <div className={`step-n step-n--${s.colour}`}>{s.n}</div>
                <h3>{s.title}</h3>
                <p>{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Theory of Mind ── */}
      <section className="section">
        <div className="section-inner">
          <div className="section-divider">
            <div className="section-divider-line" />
            <span className="section-divider-text">What is Theory of Mind?</span>
            <div className="section-divider-line" />
          </div>
          <div className="tom-card card-glow">
            <div className="tom-icon">🧠</div>
            <div className="tom-body">
              <p className="tom-text">
                Theory of Mind is the human ability to understand that other people have their
                own beliefs, emotions, knowledge, and intentions — different from yours.
              </p>
              <p className="tom-text">
                AuraSync applies this to messaging: it builds a cognitive model of your recipient
                from your real chat history, then evaluates your draft through <em>their</em> eyes.
                Not just checking grammar — predicting actual human reaction before you hit send.
              </p>
              <div className="tom-features">
                {[
                  ['🎯','False belief detection',  'Flags when you assume the recipient knows something they don\'t'],
                  ['⚡','Emotional trigger scan',   'Identifies words that may trigger stress or discomfort'],
                  ['✨','Optimised rewrite',        'Generates a version that preserves your intent, removes friction'],
                ].map(([icon, title, desc]) => (
                  <div key={title} className="tom-feature">
                    <span className="tom-feature-icon">{icon}</span>
                    <div>
                      <div className="tom-feature-title">{title}</div>
                      <div className="tom-feature-desc">{desc}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── Bottom CTA ── */}
      <section className="section section--cta">
        <div className="section-inner cta-inner">
          <h2>Ready to communicate smarter?</h2>
          <p>Upload your first chat export and run your first simulation in under 2 minutes.</p>
          <div className="hero-btns" style={{justifyContent:'center'}}>
            <button className="btn btn-primary hero-cta" onClick={() => navigate('/upload')}>
              Upload a chat →
            </button>
            <button className="btn hero-sec" onClick={() => navigate('/compose')}>
              Go to Compose
            </button>
          </div>
        </div>
      </section>
    </div>
  )
}

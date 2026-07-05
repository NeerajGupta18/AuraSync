import { useState } from 'react'
import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom'
import HomePage     from './pages/HomePage.jsx'
import UploadPage   from './pages/UploadPage.jsx'
import ComposePage  from './pages/ComposePage.jsx'
import PersonasPage from './pages/PersonasPage.jsx'
import './App.css'

function Sidebar({ collapsed, onToggle }) {
  return (
    <aside className={`sidebar ${collapsed ? 'sidebar--collapsed' : ''}`}>
      <button className="brand-btn" onClick={onToggle} title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}>
        <div className="brand-mark">
          <span>AS</span>
          <div className="brand-glow" />
        </div>
        {!collapsed && (
          <div className="brand-text">
            <span className="brand-name">AuraSync</span>
            <span className="brand-sub">AI messaging assistant</span>
          </div>
        )}
      </button>

      {!collapsed && (
        <>
          <nav className="sidebar-nav">
            {[
              { to:'/',         label:'Home',        end:true,  Icon:HomeIcon    },
              { to:'/compose',  label:'Compose',               Icon:ComposeIcon },
              { to:'/personas', label:'Personas',              Icon:PersonasIcon},
              { to:'/upload',   label:'Upload chat',           Icon:UploadIcon  },
            ].map(({ to, label, end, Icon }) => (
              <NavLink key={to} to={to} end={end}
                className={({ isActive }) => 'nav-item' + (isActive ? ' nav-item--active' : '')}>
                <Icon /><span>{label}</span>
              </NavLink>
            ))}
          </nav>
          <div className="sidebar-footer">
            <span className="status-dot" />
            <span>Backend connected</span>
          </div>
        </>
      )}
    </aside>
  )
}

export default function App() {
  const [collapsed, setCollapsed] = useState(false)
  return (
    <BrowserRouter>
      <div className="shell">
        <Sidebar collapsed={collapsed} onToggle={() => setCollapsed(v => !v)} />
        <main className={`main ${collapsed ? 'main--wide' : ''}`}>
          <Routes>
            <Route path="/"         element={<HomePage />} />
            <Route path="/compose"  element={<ComposePage />} />
            <Route path="/personas" element={<PersonasPage />} />
            <Route path="/upload"   element={<UploadPage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}

function HomeIcon()     { return <svg width="16" height="16" viewBox="0 0 16 16" fill="none"><path d="M2 6.5L8 2l6 4.5V14H10v-3.5H6V14H2V6.5z" stroke="currentColor" strokeWidth="1.3" strokeLinejoin="round"/></svg> }
function ComposeIcon()  { return <svg width="16" height="16" viewBox="0 0 16 16" fill="none"><rect x="2" y="2" width="12" height="9" rx="2" stroke="currentColor" strokeWidth="1.3"/><path d="M5 14h6M8 11v3" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round"/></svg> }
function PersonasIcon() { return <svg width="16" height="16" viewBox="0 0 16 16" fill="none"><circle cx="6" cy="5" r="2.5" stroke="currentColor" strokeWidth="1.3"/><path d="M1.5 13c0-2.5 2-4 4.5-4s4.5 1.5 4.5 4" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round"/><circle cx="12" cy="5" r="2" stroke="currentColor" strokeWidth="1.3"/><path d="M14.5 13c0-2-1.2-3.2-2.5-3.5" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round"/></svg> }
function UploadIcon()   { return <svg width="16" height="16" viewBox="0 0 16 16" fill="none"><path d="M8 2v8M5 5l3-3 3 3" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" strokeLinejoin="round"/><path d="M2.5 11v1.5A1.5 1.5 0 004 14h8a1.5 1.5 0 001.5-1.5V11" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round"/></svg> }

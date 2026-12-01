import type { PageId } from '../types'

const items: Array<{ id: PageId; label: string; icon: string }> = [
  { id: 'dashboard', label: 'Dashboard', icon: '⌂' },
  { id: 'datasets', label: 'Dataset Management', icon: '▤' },
  { id: 'parameters', label: 'Business Parameters', icon: '⚙' },
  { id: 'simulation', label: 'Dynamic Simulation', icon: '◉' },
  { id: 'scenarios', label: 'Scenario Analysis', icon: '⌁' },
  { id: 'evaluation', label: 'Model Evaluation', icon: '✓' },
  { id: 'references', label: 'Research References', icon: '▧' },
  { id: 'reports', label: 'Reports', icon: '▥' },
]

export function Sidebar({ page, onNavigate }: { page: PageId; onNavigate: (page: PageId) => void }) {
  return (
    <aside className="sidebar">
      <a className="brand" href="#" onClick={event => { event.preventDefault(); onNavigate('dashboard') }}>
        <span className="brand-mark">B</span>
        <span><strong>BeverageBiz</strong><small>Analytics workspace</small></span>
      </a>
      <div className="nav-caption">WORKSPACE</div>
      <nav aria-label="Navigasi utama">
        {items.map(item => (
          <button
            type="button"
            key={item.id}
            className={page === item.id ? 'nav-item active' : 'nav-item'}
            aria-current={page === item.id ? 'page' : undefined}
            onClick={() => onNavigate(item.id)}
          >
            <span className="nav-icon" aria-hidden="true">{item.icon}</span>
            <span>{item.label}</span>
          </button>
        ))}
      </nav>
      <div className="sidebar-foot"><span className="online-dot" /> Local research environment</div>
    </aside>
  )
}

import type { PageId } from '../types'

const titles: Record<PageId, string> = {
  dashboard: 'Dashboard',
  datasets: 'Dataset Management',
  parameters: 'Business Parameters',
  simulation: 'Dynamic Simulation',
  scenarios: 'Scenario Analysis',
  evaluation: 'Model Evaluation',
  references: 'Research References',
  reports: 'Reports & Experiments',
}

export function PageHeader({ page, onRefresh }: { page: PageId; onRefresh: () => void }) {
  return (
    <header className="page-header">
      <div>
        <div className="breadcrumb"><span>Workspace</span><span className="crumb-separator">/</span><strong>{titles[page]}</strong></div>
        <h1>{titles[page]}</h1>
      </div>
      <div className="header-actions">
        <span className="header-date">Research • Maven Roasters</span>
        <button type="button" className="button button-quiet" onClick={onRefresh} aria-label="Muat ulang data">
          <span aria-hidden="true">↻</span> Refresh
        </button>
      </div>
    </header>
  )
}

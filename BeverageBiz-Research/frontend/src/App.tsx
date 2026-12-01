import { useState } from 'react'
import { Sidebar } from './components/Sidebar'
import { PageHeader } from './components/PageHeader'
import { DashboardPage } from './pages/DashboardPage'
import { DatasetsPage } from './pages/DatasetsPage'
import { ParametersPage } from './pages/ParametersPage'
import { SimulationPage } from './pages/SimulationPage'
import { ScenariosPage } from './pages/ScenariosPage'
import { EvaluationPage } from './pages/EvaluationPage'
import { ReferencesPage } from './pages/ReferencesPage'
import { ReportsPage } from './pages/ReportsPage'
import type { PageId } from './types'
import './App.css'

export default function App() {
  const [page, setPage] = useState<PageId>('dashboard')
  const [refreshKey, setRefreshKey] = useState(0)
  const refresh = () => setRefreshKey(current => current + 1)

  return (
    <div className="app-shell">
      <Sidebar page={page} onNavigate={setPage} />
      <main className="main-content">
        <PageHeader page={page} onRefresh={refresh} />
        <div className="content-area" key={`${page}-${refreshKey}`}>
          {page === 'dashboard' && <DashboardPage />}
          {page === 'datasets' && <DatasetsPage />}
          {page === 'parameters' && <ParametersPage />}
          {page === 'simulation' && <SimulationPage />}
          {page === 'scenarios' && <ScenariosPage />}
          {page === 'evaluation' && <EvaluationPage />}
          {page === 'references' && <ReferencesPage />}
          {page === 'reports' && <ReportsPage />}
        </div>
        <footer className="app-footer"><span>BeverageBiz Analytics</span><span>Research simulation workspace · Maven Roasters data 2023</span></footer>
      </main>
    </div>
  )
}

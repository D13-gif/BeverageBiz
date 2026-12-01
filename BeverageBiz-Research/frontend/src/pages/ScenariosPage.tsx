import { useCallback, useEffect, useState } from 'react'
import { api } from '../services/api'
import type { Dataset, Parameters, Scenario, ScenarioSummary } from '../types'
import { DataTable } from '../components/DataTable'
import { EmptyState, ErrorState, LoadingState } from '../components/Feedback'
import { useAction } from '../hooks/useAction'
import { formatCurrency, formatNumber } from '../utils/format'

const scenarioDescriptions: Record<string, string> = {
  S1: 'Reference baseline',
  S2: 'Demand increases by 10%',
  S3: 'Demand decreases by 10%',
  S4: 'Material cost increases by 15%',
  S5: 'Demand and material cost increase',
  S6: 'Demand increases; material cost decreases by 5%',
}

export function ScenariosPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [datasetId, setDatasetId] = useState('')
  const [parameters, setParameters] = useState<Parameters | null>(null)
  const [scenarios, setScenarios] = useState<Scenario[]>([])
  const [comparison, setComparison] = useState<ScenarioSummary[]>([])
  const action = useAction()
  const runAction = action.run

  const load = useCallback(async () => {
    const [datasetList, params, scenarioList] = await Promise.all([api.datasets(), api.defaultParameters(), api.scenarios()])
    const processed = datasetList.filter(item => item.status === 'processed')
    setDatasets(processed)
    setDatasetId(current => current || processed[0]?.id || '')
    setParameters(params)
    setScenarios(scenarioList)
  }, [])
  useEffect(() => { void runAction(load) }, [runAction, load])

  const compare = () => action.run(async () => {
    if (!datasetId || !parameters) throw new Error('Dataset terproses dan parameter harus tersedia.')
    const daily = await api.datasetDaily(datasetId)
    const result = await api.compareScenarios({ daily_data: daily.rows, parameters })
    setComparison(result.comparison)
  }, 'Enam skenario berhasil dibandingkan.')

  if (action.loading && !parameters) return <LoadingState label="Memuat konfigurasi skenario…" />
  return (
    <div className="page-stack">
      {action.error && <ErrorState message={action.error} onRetry={() => void action.run(load)} />}
      {action.success && <div className="alert alert-success" role="status">{action.success}</div>}
      <section className="panel">
        <div className="panel-heading"><div><h2>Experiment scenarios</h2><p>Semua faktor diambil dari konfigurasi skenario backend.</p></div><div className="inline-controls">
          <label className="compact-field">Dataset<select value={datasetId} onChange={event => setDatasetId(event.target.value)}>{datasets.map(item => <option key={item.id} value={item.id}>{item.filename}</option>)}</select></label>
          <button type="button" className="button button-primary" disabled={action.loading || !datasetId} onClick={() => void compare()}>{action.loading ? 'Comparing…' : 'Compare scenarios'}</button>
        </div></div>
        <div className="scenario-cards">{scenarios.map(item => {
          const id = item.scenario_id || item.id || ''
          return <article className="scenario-card" key={id}><div className="scenario-badge">{id}</div><div><h3>{item.name}</h3><p>{scenarioDescriptions[id] || item.description || 'Custom scenario'}</p><small>Demand ×{formatNumber(item.demand_factor, 2)} · Material cost ×{formatNumber(item.material_cost_factor, 2)}</small></div></article>
        })}</div>
      </section>
      {comparison.length ? <section className="panel"><div className="panel-heading"><div><h2>Scenario comparison</h2><p>Profit dan biaya merupakan hasil simulasi berdasarkan parameter aktif.</p></div></div><DataTable rows={comparison} columns={[
        { key: 'scenario_id', title: 'Scenario', render: row => <><strong>{row.scenario_id}</strong> · {row.scenario_name}</> },
        { key: 'total_sales', title: 'Sales', render: row => formatNumber(row.total_sales) },
        { key: 'total_revenue', title: 'Revenue', render: row => formatCurrency(row.total_revenue) },
        { key: 'total_variable_material_cost', title: 'Variable cost', render: row => formatCurrency(row.total_variable_material_cost) },
        { key: 'total_fixed_operating_cost', title: 'Fixed cost', render: row => formatCurrency(row.total_fixed_operating_cost) },
        { key: 'total_profit', title: 'Profit', render: row => formatCurrency(row.total_profit) },
        { key: 'final_inventory', title: 'Final inventory', render: row => formatNumber(row.final_inventory, 1) },
        { key: 'service_level', title: 'Service level', render: row => `${formatNumber(row.service_level, 1)}%` },
      ]} /></section> : <EmptyState title="Comparison not run" detail="Jalankan perbandingan untuk menampilkan hasil backend." />}
    </div>
  )
}

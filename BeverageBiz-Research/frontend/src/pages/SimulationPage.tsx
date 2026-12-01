import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../services/api'
import type { Dataset, Parameters, Scenario, SimulationResult, SimulationRun } from '../types'
import { DataTable } from '../components/DataTable'
import { LineChart } from '../components/Charts'
import { KpiCard } from '../components/KpiCard'
import { EmptyState, ErrorState, LoadingState } from '../components/Feedback'
import { useAction } from '../hooks/useAction'
import { formatCurrency, formatNumber } from '../utils/format'
import { validateDateRange, validateParameters } from '../utils/validation'

export function SimulationPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [scenarios, setScenarios] = useState<Scenario[]>([])
  const [parameters, setParameters] = useState<Parameters | null>(null)
  const [datasetId, setDatasetId] = useState('')
  const [scenarioId, setScenarioId] = useState('S1')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [run, setRun] = useState<SimulationRun | null>(null)
  const [results, setResults] = useState<SimulationResult[]>([])
  const [validation, setValidation] = useState<string[]>([])
  const action = useAction()
  const runAction = action.run

  const load = useCallback(async () => {
    const [datasetList, scenarioList, defaultParams] = await Promise.all([
      api.datasets(),
      api.scenarios(),
      api.defaultParameters(),
    ])
    const processed = datasetList.filter(dataset => dataset.status === 'processed')
    setDatasets(processed)
    setScenarios(scenarioList)
    setParameters(defaultParams)
    setDatasetId(current => current || processed[0]?.id || '')
    const selected = processed.find(item => item.id === datasetId) || processed[0]
    if (selected) {
      setStartDate(current => current || selected.date_range_start || '')
      setEndDate(current => current || selected.date_range_end || '')
    }
  }, [datasetId])
  useEffect(() => { void runAction(load) }, [runAction, load])

  const selectedScenario = useMemo(() => scenarios.find(item => (item.scenario_id || item.id) === scenarioId), [scenarioId, scenarios])
  const selectedDataset = datasets.find(item => item.id === datasetId)

  const runSimulation = async (event: React.FormEvent) => {
    event.preventDefault()
    if (!parameters || !selectedScenario || !datasetId) {
      action.setError('Dataset terproses, parameter, dan skenario wajib tersedia.')
      return
    }
    const issues = validateParameters(parameters)
    const dateIssue = validateDateRange(startDate, endDate)
    const errors = [...issues, ...(dateIssue ? [dateIssue] : [])]
    setValidation(errors)
    if (errors.length) return

    await action.run(async () => {
      let paramsId = parameters.id
      if (!paramsId) {
        const saved = await api.createParameters({
          ...parameters,
          name: 'Parameter eksperimen',
          description: 'Snapshot parameter untuk eksperimen yang disimpan.',
          source: 'Asumsi sementara',
          is_default: false,
        })
        paramsId = saved.id
      }
      const savedRun = await api.simulateSaved({
        experiment_id: `exp-${Date.now()}`,
        scenario_id: scenarioId,
        dataset_id: datasetId,
        parameters_id: paramsId,
        start_date: startDate,
        end_date: endDate,
      })
      const dailyResults = await api.simulationResults(savedRun.id)
      setRun(savedRun)
      setResults(dailyResults)
      return savedRun
    }, 'Simulasi selesai dan tersimpan sebagai eksperimen.')
  }

  if (action.loading && !parameters) return <LoadingState label="Menyiapkan dataset dan konfigurasi simulasi…" />
  if (action.error && !parameters) return <ErrorState message={action.error} onRetry={() => void action.run(load)} />

  return (
    <div className="page-stack">
      {action.error && <ErrorState message={action.error} />}
      {action.success && <div className="alert alert-success" role="status">{action.success}</div>}
      <section className="panel">
        <div className="panel-heading"><div><h2>Configure experiment</h2><p>Simulasi deterministik dari data harian Coffee yang dipilih.</p></div><span className="tag tag-assumption">Parameter: {parameters?.name || 'default'}</span></div>
        <form className="simulation-form" onSubmit={runSimulation}>
          <label className="field"><span className="field-label">Processed dataset</span><select value={datasetId} onChange={event => {
            const nextId = event.target.value
            setDatasetId(nextId)
            const nextDataset = datasets.find(item => item.id === nextId)
            setStartDate(nextDataset?.date_range_start || '')
            setEndDate(nextDataset?.date_range_end || '')
          }}>{datasets.map(dataset => <option key={dataset.id} value={dataset.id}>{dataset.filename}</option>)}</select></label>
          <label className="field"><span className="field-label">Scenario</span><select value={scenarioId} onChange={event => setScenarioId(event.target.value)}>{scenarios.map(item => {
            const id = item.scenario_id || item.id || ''
            return <option key={id} value={id}>{id} · {item.name}</option>
          })}</select></label>
          <label className="field"><span className="field-label">Start date</span><input type="date" value={startDate} min={selectedDataset?.date_range_start || undefined} max={selectedDataset?.date_range_end || undefined} onChange={event => setStartDate(event.target.value)} required /></label>
          <label className="field"><span className="field-label">End date</span><input type="date" value={endDate} min={selectedDataset?.date_range_start || undefined} max={selectedDataset?.date_range_end || undefined} onChange={event => setEndDate(event.target.value)} required /></label>
          <div className="parameter-summary"><strong>Parameter snapshot</strong><span>Inventory {formatNumber(parameters?.initial_inventory)} material units</span><span>Capacity {formatNumber(parameters?.production_capacity)} coffee units/day</span><span>Material cost {formatCurrency(parameters?.material_unit_cost)} / unit</span><span>Fixed cost {formatCurrency(parameters?.fixed_operating_cost)} / day</span></div>
          {validation.length > 0 && <ul className="validation-list">{validation.map(issue => <li key={issue}>{issue}</li>)}</ul>}
          <div className="form-footer"><span>Output mencatat parameter dan skenario yang digunakan.</span><button type="submit" className="button button-primary" disabled={action.loading || !datasets.length}>{action.loading ? 'Running…' : '▶ Run simulation'}</button></div>
        </form>
      </section>
      {run ? <>
        <section className="kpi-grid">
          <KpiCard label="Demand" value={formatNumber(run.total_demand)} note={`${run.num_days} simulation days`} icon="↗" />
          <KpiCard label="Sales fulfilled" value={formatNumber(run.total_sales)} note={`Service level ${formatNumber(run.service_level, 1)}%`} icon="✓" />
          <KpiCard label="Total operating cost" value={formatCurrency((run.total_variable_cost || 0) + (run.total_fixed_cost || 0))} note="Model output" icon="−" />
          <KpiCard label="Operating profit" value={formatCurrency(run.total_profit)} note="Simulated, not actual company profit" icon="◒" />
        </section>
        <section className="dashboard-grid">
          <article className="panel chart-panel"><div className="panel-heading"><div><h2>Inventory, demand & production</h2><p>Daily simulated units</p></div></div><LineChart labels={results.map(row => row.date.slice(5))} series={[
            { name: 'Demand', values: results.map(row => row.scenario_demand), color: '#c08436' },
            { name: 'Production', values: results.map(row => row.production), color: '#287654' },
            { name: 'Sales', values: results.map(row => row.sales), color: '#8a66a8' },
            { name: 'Closing stock', values: results.map(row => row.material_inventory_closing), color: '#5684c3' },
          ]} /></article>
          <article className="panel chart-panel"><div className="panel-heading"><div><h2>Revenue, cost & profit</h2><p>USD per day</p></div></div><LineChart labels={results.map(row => row.date.slice(5))} series={[
            { name: 'Revenue', values: results.map(row => row.revenue), color: '#287654' },
            { name: 'Operating cost', values: results.map(row => row.total_operating_cost), color: '#c08436' },
            { name: 'Profit', values: results.map(row => row.operating_profit), color: '#5684c3' },
          ]} valueFormat={value => formatNumber(value)} /></article>
        </section>
        <section className="panel"><div className="panel-heading"><div><h2>Daily results</h2><p>Experiment {run.experiment_id} · model {run.model_version}</p></div></div><DataTable rows={results} columns={[
          { key: 'date', title: 'Date' },
          { key: 'scenario_demand', title: 'Demand', render: row => formatNumber(row.scenario_demand, 1) },
          { key: 'production', title: 'Production', render: row => formatNumber(row.production, 1) },
          { key: 'sales', title: 'Sales', render: row => formatNumber(row.sales, 1) },
          { key: 'material_inventory_closing', title: 'Closing stock', render: row => formatNumber(row.material_inventory_closing, 1) },
          { key: 'revenue', title: 'Revenue', render: row => formatCurrency(row.revenue) },
          { key: 'total_operating_cost', title: 'Cost', render: row => formatCurrency(row.total_operating_cost) },
          { key: 'operating_profit', title: 'Profit', render: row => formatCurrency(row.operating_profit) },
        ]} /></section>
      </> : <EmptyState title="No simulation run yet" detail="Atur periode dan skenario, lalu jalankan eksperimen untuk melihat hasil dari backend." />}
    </div>
  )
}

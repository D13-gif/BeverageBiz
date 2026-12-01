import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../services/api'
import type { Dataset, Parameters, Scenario, ValidationReport, SensitivityResult } from '../types'
import { DataTable } from '../components/DataTable'
import { EmptyState, ErrorState, LoadingState } from '../components/Feedback'
import { useAction } from '../hooks/useAction'
import { formatCurrency, formatNumber } from '../utils/format'
import { validateParameters } from '../utils/validation'

type Metric = { name: string; value: string; note: string }

function correlation(actual: number[], simulated: number[]): number | null {
  if (actual.length < 2 || actual.length !== simulated.length) return null
  const meanA = actual.reduce((sum, value) => sum + value, 0) / actual.length
  const meanS = simulated.reduce((sum, value) => sum + value, 0) / simulated.length
  const numerator = actual.reduce((sum, value, index) => sum + (value - meanA) * (simulated[index] - meanS), 0)
  const denominator = Math.sqrt(actual.reduce((sum, value) => sum + (value - meanA) ** 2, 0) * simulated.reduce((sum, value) => sum + (value - meanS) ** 2, 0))
  return denominator ? numerator / denominator : null
}

function calculateMetrics(actual: number[], simulated: number[], label: string): Metric[] {
  const differences = actual.map((value, index) => value - simulated[index])
  const mae = differences.reduce((sum, value) => sum + Math.abs(value), 0) / Math.max(differences.length, 1)
  const rmse = Math.sqrt(differences.reduce((sum, value) => sum + value ** 2, 0) / Math.max(differences.length, 1))
  const mapePairs = actual.map((value, index) => ({ actual: value, simulated: simulated[index] })).filter(pair => pair.actual !== 0)
  const mape = mapePairs.length ? mapePairs.reduce((sum, pair) => sum + Math.abs((pair.actual - pair.simulated) / pair.actual), 0) / mapePairs.length * 100 : null
  const corr = correlation(actual, simulated)
  return [
    { name: `${label} MAE`, value: formatNumber(mae, 2), note: 'Rata-rata error absolut' },
    { name: `${label} RMSE`, value: formatNumber(rmse, 2), note: 'Error kuadrat akar rata-rata' },
    { name: `${label} MAPE`, value: mape === null ? 'N/A' : `${formatNumber(mape, 2)}%`, note: 'Mengabaikan observasi aktual nol' },
    { name: `${label} correlation`, value: corr === null ? 'N/A' : formatNumber(corr, 3), note: 'Korelasi seri observed dan simulated' },
  ]
}

export function EvaluationPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [datasetId, setDatasetId] = useState('')
  const [parameters, setParameters] = useState<Parameters | null>(null)
  const [scenarios, setScenarios] = useState<Scenario[]>([])
  const [validation, setValidation] = useState<ValidationReport | null>(null)
  const [metrics, setMetrics] = useState<Metric[]>([])
  const [sensitivity, setSensitivity] = useState<SensitivityResult[]>([])
  const [sensitivityParameter, setSensitivityParameter] = useState('material_unit_cost')
  const [sensitivityValues, setSensitivityValues] = useState('')
  const action = useAction()
  const runAction = action.run
  const localIssues = useMemo(() => parameters ? validateParameters(parameters) : [], [parameters])

  const load = useCallback(async () => {
    const [datasetList, parameterSet, scenarioList] = await Promise.all([api.datasets(), api.defaultParameters(), api.scenarios()])
    const processed = datasetList.filter(item => item.status === 'processed')
    setDatasets(processed)
    setDatasetId(current => current || processed[0]?.id || '')
    setParameters(parameterSet)
    setScenarios(scenarioList)
    setSensitivityValues([
      parameterSet.material_unit_cost * 0.8,
      parameterSet.material_unit_cost,
      parameterSet.material_unit_cost * 1.2,
    ].map(value => value.toString()).join(', '))
  }, [])
  useEffect(() => { void runAction(load) }, [runAction, load])

  const runEvaluation = () => action.run(async () => {
    if (!parameters || !datasetId) throw new Error('Pilih dataset terproses dan parameter yang valid.')
    const parameterErrors = validateParameters(parameters)
    if (parameterErrors.length) throw new Error(parameterErrors.join(' '))
    const baseline = scenarios.find(item => (item.scenario_id || item.id) === 'S1')
    if (!baseline) throw new Error('Konfigurasi skenario baseline S1 tidak tersedia dari backend.')
    const baselineConfig: Scenario = {
      scenario_id: 'S1',
      name: baseline.name,
      demand_factor: baseline.demand_factor,
      material_cost_factor: baseline.material_cost_factor,
      description: baseline.description,
    }
    const daily = await api.datasetDaily(datasetId)
    const [tests, s1] = await Promise.all([
      api.evaluate({ daily_data: daily.rows, parameters }),
      api.simulate({
        daily_data: daily.rows,
        parameters,
        scenario: baselineConfig,
      }),
    ])
    setValidation(tests)
    const actualSales = s1.results.map(row => row.demand_observed)
    const actualRevenue = daily.rows.map(row => Number(row.revenue_observed))
    setMetrics([
      ...calculateMetrics(actualSales, s1.results.map(row => row.sales), 'Sales (unit)'),
      ...calculateMetrics(actualRevenue, s1.results.map(row => row.revenue), 'Revenue (USD)'),
    ])
    const values = sensitivityValues.split(',').map(value => Number(value.trim())).filter(Number.isFinite)
    if (!values.length) throw new Error('Masukkan nilai sensitivitas numerik yang valid.')
    const response = await api.sensitivity({
      daily_data: daily.rows,
      parameters,
      scenario: baselineConfig,
      parameter_name: sensitivityParameter,
      parameter_values: values,
    })
    setSensitivity(response.results)
    return tests
  }, 'Evaluasi, baseline comparison, dan analisis sensitivitas selesai.')

  if (action.loading && !parameters) return <LoadingState label="Memuat konfigurasi evaluasi…" />
  return (
    <div className="page-stack">
      {action.error && <ErrorState message={action.error} onRetry={() => void action.run(load)} />}
      {action.success && <div className="alert alert-success" role="status">{action.success}</div>}
      <section className="panel">
        <div className="panel-heading"><div><h2>Validation setup</h2><p>Pemeriksaan parameter berjalan sebelum uji model di backend.</p></div><button type="button" className="button button-primary" disabled={action.loading} onClick={() => void runEvaluation()}>{action.loading ? 'Running tests…' : 'Run evaluation'}</button></div>
        <div className="evaluation-controls">
          <label className="field"><span className="field-label">Processed dataset</span><select value={datasetId} onChange={event => setDatasetId(event.target.value)}>{datasets.map(item => <option key={item.id} value={item.id}>{item.filename}</option>)}</select></label>
          <div className={`validation-summary ${localIssues.length ? 'invalid' : 'valid'}`}><strong>{localIssues.length ? 'Parameter input invalid' : 'Parameter ranges valid'}</strong><span>{localIssues.length ? localIssues.join(' ') : 'Unit metadata tersedia; backend juga memvalidasi rentang sebelum simulasi.'}</span></div>
          <label className="field"><span className="field-label">Sensitivity parameter</span><select value={sensitivityParameter} onChange={event => {
            const key = event.target.value
            setSensitivityParameter(key)
            const base = Number(parameters?.[key as keyof Parameters])
            const values = key === 'lead_time'
              ? [Math.max(0, Math.floor(base * 0.8)), Math.round(base), Math.ceil(base * 1.2)]
              : [base * 0.8, base, base * 1.2]
            setSensitivityValues(values.map(value => Number.isInteger(value) ? String(value) : value.toFixed(2)).join(', '))
          }}>{[
            ['material_unit_cost','Material unit cost (USD/unit)'],
            ['production_capacity','Production capacity (units/day)'],
            ['initial_inventory','Initial inventory (material units)'],
            ['safety_stock','Safety stock (material units)'],
            ['target_inventory','Target inventory (material units)'],
            ['material_per_unit','Material required per unit'],
          ].map(([value,label]) => <option key={value} value={value}>{label}</option>)}</select></label>
          <label className="field"><span className="field-label">Values to test (comma separated)</span><input value={sensitivityValues} onChange={event => setSensitivityValues(event.target.value)} placeholder="Masukkan nilai parameter" /></label>
        </div>
      </section>
      {validation && <section className="panel">
        <div className={`evaluation-banner ${validation.all_passed ? 'valid' : 'invalid'}`}><strong>{validation.all_passed ? 'All validation checks passed' : 'Validation failures detected'}</strong><span>{validation.passed_tests} / {validation.total_tests} checks passed</span></div>
        <h3>Equation consistency</h3><ValidationTable rows={validation.equation_tests} />
        <h3>Boundary checks</h3><ValidationTable rows={validation.boundary_tests} />
        <h3>Behavior checks</h3><div className="test-grid">{Object.entries(validation.behavioral_tests).map(([name, passed]) => <div key={name}><span>{name.replaceAll('_', ' ')}</span><b className={passed ? 'test-pass' : 'test-fail'}>{passed ? 'PASS' : 'FAIL'}</b></div>)}</div>
      </section>}
      {metrics.length > 0 && <section className="panel">
        <div className="panel-heading"><div><h2>Baseline vs observed</h2><p>Metrik computed from current dataset and current baseline simulation; zero-actual days excluded from MAPE.</p></div><span className="tag tag-simulated">Simulation ≠ forecast</span></div>
        <div className="metric-grid">{metrics.map(metric => <article key={metric.name}><span>{metric.name}</span><strong>{metric.value}</strong><small>{metric.note}</small></article>)}</div>
      </section>}
      {sensitivity.length > 0 && <section className="panel"><div className="panel-heading"><div><h2>Sensitivity analysis</h2><p>Profit, service level, and cash outputs for values submitted to the backend.</p></div></div><DataTable rows={sensitivity} columns={[
        { key: sensitivityParameter, title: sensitivityParameter },
        { key: 'total_profit', title: 'Total profit', render: row => formatCurrency(row.total_profit) },
        { key: 'service_level', title: 'Service level', render: row => `${formatNumber(row.service_level, 1)}%` },
        { key: 'final_cash', title: 'Final cash', render: row => formatCurrency(row.final_cash) },
      ]} /></section>}
      {!validation && <EmptyState title="Evaluation not run" detail="Pilih parameter dan jalankan evaluasi untuk memanggil pengujian model serta analisis sensitivitas." />}
    </div>
  )
}

function ValidationTable({ rows }: { rows: Record<string, Record<string, boolean>> }) {
  const data = Object.entries(rows).flatMap(([scenario, tests]) => Object.entries(tests).map(([test, passed]) => ({ scenario, test, passed })))
  return <DataTable rows={data} columns={[
    { key: 'scenario', title: 'Scenario' },
    { key: 'test', title: 'Check' },
    { key: 'passed', title: 'Result', render: row => <b className={row.passed ? 'test-pass' : 'test-fail'}>{row.passed ? 'PASS' : 'FAIL'}</b> },
  ]} />
}

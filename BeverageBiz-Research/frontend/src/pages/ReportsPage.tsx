import { useCallback, useEffect, useState } from 'react'
import { api } from '../services/api'
import type { SimulationResult, SimulationRun } from '../types'
import { DataTable } from '../components/DataTable'
import { EmptyState, ErrorState, LoadingState } from '../components/Feedback'
import { LineChart } from '../components/Charts'
import { KpiCard } from '../components/KpiCard'
import { useAction } from '../hooks/useAction'
import { downloadBlob, downloadCsv, formatCurrency, formatNumber } from '../utils/format'

export function ReportsPage() {
  const [runs, setRuns] = useState<SimulationRun[]>([])
  const [selected, setSelected] = useState<SimulationRun | null>(null)
  const [results, setResults] = useState<SimulationResult[]>([])
  const [loadingDetails, setLoadingDetails] = useState(false)
  const action = useAction()
  const runAction = action.run

  const load = useCallback(async () => setRuns(await api.simulationRuns()), [])
  useEffect(() => { void runAction(load) }, [runAction, load])

  const inspect = async (run: SimulationRun) => {
    setLoadingDetails(true)
    action.setError('')
    try {
      const [detail, daily] = await Promise.all([api.simulationRun(run.id), api.simulationResults(run.id)])
      setSelected(detail)
      setResults(daily)
    } catch (reason) {
      action.setError(reason instanceof Error ? reason.message : 'Hasil eksperimen gagal dimuat.')
    } finally {
      setLoadingDetails(false)
    }
  }

  const exportBackend = async (format: 'csv' | 'json' | 'excel') => action.run(async () => {
    if (!selected) throw new Error('Pilih eksperimen yang akan diekspor.')
    const blob = await api.exportRuns([selected.id], format)
    downloadBlob(blob, `simulation-${selected.experiment_id}.${format === 'excel' ? 'xlsx' : format}`)
  }, 'File laporan berhasil diunduh.')

  return (
    <div className="page-stack">
      {action.error && <ErrorState message={action.error} onRetry={() => void action.run(load)} />}
      {action.success && <div className="alert alert-success" role="status">{action.success}</div>}
      <section className="panel">
        <div className="panel-heading"><div><h2>Experiment history</h2><p>Eksperimen persisted dari database, terbaru ditampilkan pertama.</p></div><button type="button" className="button button-quiet" onClick={() => void action.run(load)}>Refresh history</button></div>
        {action.loading && !runs.length ? <LoadingState /> : runs.length ? <DataTable rows={runs} columns={[
          { key: 'created_at', title: 'Run time', render: row => new Date(row.created_at).toLocaleString('id-ID') },
          { key: 'experiment_id', title: 'Experiment ID' },
          { key: 'scenario_id', title: 'Scenario' },
          { key: 'start_date', title: 'Period', render: row => `${row.start_date || '—'} — ${row.end_date || '—'}` },
          { key: 'total_sales', title: 'Sales', render: row => formatNumber(row.total_sales) },
          { key: 'total_profit', title: 'Profit', render: row => formatCurrency(row.total_profit) },
          { key: 'id', title: 'Action', render: row => <button type="button" className="table-link" onClick={() => void inspect(row)}>View report</button> },
        ]} /> : <EmptyState title="No saved experiments" detail="Selesaikan simulasi dari Dynamic Simulation untuk membuat report history." />}
      </section>
      {selected && <section className="page-stack">
        <div className="panel-heading report-heading"><div><h2>Experiment {selected.experiment_id}</h2><p>{selected.scenario_snapshot?.name || selected.scenario_id} • {selected.start_date} — {selected.end_date} • model {selected.model_version}</p></div><div className="inline-controls">
          <button type="button" className="button button-quiet" disabled={action.loading || !results.length} onClick={() => downloadCsv(results as unknown as Array<Record<string, unknown>>, `${selected.experiment_id}-daily.csv`)}>Export daily CSV</button>
          <button type="button" className="button button-primary" disabled={action.loading} onClick={() => void exportBackend('csv')}>Export report</button>
        </div></div>
        {loadingDetails ? <LoadingState label="Memuat detail eksperimen…" /> : <>
          <div className="kpi-grid">
            <KpiCard label="Sales" value={formatNumber(selected.total_sales)} note="Simulated units" icon="↗" />
            <KpiCard label="Revenue" value={formatCurrency(selected.total_revenue)} note="Model output" icon="$" />
            <KpiCard label="Operating cost" value={formatCurrency((selected.total_variable_cost || 0) + (selected.total_fixed_cost || 0))} note="Variable + fixed cost" icon="−" />
            <KpiCard label="Profit" value={formatCurrency(selected.total_profit)} note="Simulated, not actual profit" icon="◒" />
          </div>
          <section className="panel chart-panel"><div className="panel-heading"><div><h2>Daily experiment outputs</h2><p>Source: persisted simulation results</p></div></div><LineChart labels={results.map(row => row.date.slice(5))} series={[
            { name: 'Revenue', values: results.map(row => row.revenue), color: '#287654' },
            { name: 'Operating cost', values: results.map(row => row.total_operating_cost), color: '#c08436' },
            { name: 'Profit', values: results.map(row => row.operating_profit), color: '#5684c3' },
          ]} valueFormat={value => formatNumber(value)} /></section>
          <section className="panel"><div className="panel-heading"><div><h2>Daily results table</h2><p>Full experiment output, searchable and paginated.</p></div></div><DataTable rows={results} columns={[
            { key: 'date', title: 'Date' },
            { key: 'scenario_demand', title: 'Demand', render: row => formatNumber(row.scenario_demand, 1) },
            { key: 'production', title: 'Production', render: row => formatNumber(row.production, 1) },
            { key: 'sales', title: 'Sales', render: row => formatNumber(row.sales, 1) },
            { key: 'material_inventory_closing', title: 'Closing stock', render: row => formatNumber(row.material_inventory_closing, 1) },
            { key: 'revenue', title: 'Revenue', render: row => formatCurrency(row.revenue) },
            { key: 'total_operating_cost', title: 'Cost', render: row => formatCurrency(row.total_operating_cost) },
            { key: 'operating_profit', title: 'Profit', render: row => formatCurrency(row.operating_profit) },
          ]} /></section>
          <section className="panel"><h3>Reproducibility snapshot</h3><div className="assumption-list"><div><span>Scenario</span><strong>{selected.scenario_snapshot?.name || selected.scenario_id}</strong><small>{selected.scenario_snapshot?.demand_factor ?? '—'} demand factor · {selected.scenario_snapshot?.material_cost_factor ?? '—'} cost factor</small></div><div><span>Parameters</span><strong>{selected.parameters_snapshot?.name || 'Saved parameter set'}</strong><small>{selected.parameters_snapshot ? `${formatNumber(selected.parameters_snapshot.production_capacity)} units/day · ${formatCurrency(selected.parameters_snapshot.material_unit_cost)}/material unit` : 'Snapshot tidak tersedia untuk eksperimen lama.'}</small></div></div></section>
        </>}
      </section>}
    </div>
  )
}

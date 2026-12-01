import { useCallback, useEffect, useState } from 'react'
import { api } from '../services/api'
import type { Dashboard, SimulationResult, SimulationRun } from '../types'
import { LineChart } from '../components/Charts'
import { KpiCard } from '../components/KpiCard'
import { DataTable } from '../components/DataTable'
import { EmptyState, ErrorState, LoadingState } from '../components/Feedback'
import { formatCurrency, formatNumber } from '../utils/format'
import { useAction } from '../hooks/useAction'

export function DashboardPage() {
  const [dashboard, setDashboard] = useState<Dashboard | null>(null)
  const [runs, setRuns] = useState<SimulationRun[]>([])
  const [lastResults, setLastResults] = useState<SimulationResult[]>([])
  const action = useAction()
  const runAction = action.run

  const load = useCallback(async () => {
    const [overview, history] = await Promise.all([api.dashboard(), api.simulationRuns()])
    setDashboard(overview)
    setRuns(history)
    setLastResults(history[0] ? await api.simulationResults(history[0].id) : [])
  }, [])
  useEffect(() => { void runAction(load) }, [runAction, load])

  if (action.loading) return <LoadingState label="Memuat ringkasan observasi dan eksperimen…" />
  if (action.error) return <ErrorState message={action.error} onRetry={() => void action.run(load)} />
  if (!dashboard) return <EmptyState title="Data dashboard belum tersedia" detail="Backend belum menyediakan dataset terproses." />

  const labels = lastResults.map(row => row.date.slice(5))
  const expenses = lastResults.map(row => row.total_operating_cost)
  const profits = lastResults.map(row => row.operating_profit)
  return (
    <div className="page-stack">
      <section className="kpi-grid">
        <KpiCard label="Coffee units sold" value={formatNumber(dashboard.total_coffee_sold)} note="Data observasi, seluruh periode" icon="↗" />
        <KpiCard label="Observed revenue" value={formatCurrency(dashboard.total_revenue)} note="Data transaksi Maven Roasters" icon="$" />
        <KpiCard label="Simulation costs" value={formatCurrency(runs[0]?.total_variable_cost === null || runs[0]?.total_variable_cost === undefined ? undefined : runs[0].total_variable_cost + (runs[0].total_fixed_cost || 0))} note={runs[0] ? `Eksperimen terakhir • ${runs[0].scenario_id}` : 'Belum ada eksperimen tersimpan'} icon="−" />
        <KpiCard label="Simulation profit" value={formatCurrency(runs[0]?.total_profit)} note={runs[0] ? 'Hasil model, bukan profit aktual' : 'Belum ada eksperimen tersimpan'} icon="◒" />
      </section>

      <section className="dashboard-grid">
        <article className="panel chart-panel">
          <div className="panel-heading"><div><h2>Sales trend</h2><p>Observed units • {dashboard.date_range_start} — {dashboard.date_range_end}</p></div><span className="tag tag-observed">Observed</span></div>
          <LineChart labels={dashboard.daily_sales_trend.map(row => row.date.slice(5))} series={[{ name: 'Coffee units', values: dashboard.daily_sales_trend.map(row => row.units), color: '#287654' }]} />
        </article>
        <article className="panel chart-panel">
          <div className="panel-heading"><div><h2>Revenue, cost & profit</h2><p>Simulation output • latest saved experiment</p></div><span className="tag tag-simulated">Simulation</span></div>
          {lastResults.length
            ? <LineChart labels={labels} series={[
              { name: 'Revenue', values: lastResults.map(row => row.revenue), color: '#287654' },
              { name: 'Operating cost', values: expenses, color: '#c08436' },
              { name: 'Profit', values: profits, color: '#5684c3' },
            ]} valueFormat={value => formatNumber(value, 0)} />
            : <EmptyState title="Belum ada simulasi tersimpan" detail="Jalankan simulasi untuk melihat kurva pendapatan, biaya, dan profit model." />}
        </article>
      </section>

      <section className="panel">
        <div className="panel-heading"><div><h2>Latest experiments</h2><p>Riwayat simulasi dari database</p></div><span className="table-count">{runs.length} tersimpan</span></div>
        {runs.length ? <DataTable rows={runs.slice(0, 5)} pageSize={5} columns={[
          { key: 'created_at', title: 'Executed', render: row => new Date(row.created_at).toLocaleString('id-ID') },
          { key: 'scenario_id', title: 'Scenario' },
          { key: 'total_sales', title: 'Simulated sales', render: row => formatNumber(row.total_sales) },
          { key: 'total_revenue', title: 'Revenue', render: row => formatCurrency(row.total_revenue) },
          { key: 'total_profit', title: 'Profit', render: row => formatCurrency(row.total_profit) },
          { key: 'service_level', title: 'Service level', render: row => `${formatNumber(row.service_level, 1)}%` },
        ]} /> : <EmptyState title="No experiment history" detail="Hasil simulasi yang disimpan akan muncul di sini." />}
      </section>
      <p className="research-note">Historical revenue and sales are observed data. Costs, service level, and profit are model outputs based on explicitly stated assumptions.</p>
    </div>
  )
}

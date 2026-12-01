import { useEffect, useState } from 'react'
import './App.css'
import { apiGet, apiPost, apiUpload } from './api'

type Page = 'Dashboard' | 'Dataset' | 'Parameter' | 'Simulasi' | 'Skenario' | 'Evaluasi' | 'Referensi' | 'Laporan'

type Dashboard = {
  total_coffee_sold: number
  total_revenue: number
  avg_daily_sales: number
  avg_selling_price: number
  date_range_start: string
  date_range_end: string
  total_days: number
  daily_sales_trend: Array<{ date: string; units: number }>
  daily_revenue_trend: Array<{ date: string; revenue: number }>
  sales_by_day_of_week: Record<string, number>
}

type Dataset = { id: string; name: string; filename: string; total_rows: number; coffee_rows: number | null; daily_rows: number | null; status: string; created_at: string }
type Scenario = { scenario_id: string; name: string; demand_factor: number; material_cost_factor: number; description: string }
type Comparison = { scenario_id: string; scenario_name: string; total_demand: number; total_sales: number; total_revenue: number; total_profit: number; final_cash: number; service_level: number }
type SimulationResponse = { results: Array<Record<string, unknown>>; metadata: Record<string, unknown>; summary: Record<string, number> }

const pages: Page[] = ['Dashboard', 'Dataset', 'Parameter', 'Simulasi', 'Skenario', 'Evaluasi', 'Referensi', 'Laporan']

const defaultParameters = {
  material_per_unit: 1,
  material_unit_cost: 0.8,
  initial_inventory: 5000,
  safety_stock: 500,
  target_inventory: 3000,
  lead_time: 3,
  production_capacity: 1000,
  fixed_operating_cost: 200,
  initial_cash: 0,
  demand_factor: 1,
  material_cost_factor: 1,
}

function formatNumber(value: number, digits = 0) {
  return new Intl.NumberFormat('id-ID', { maximumFractionDigits: digits }).format(value)
}

function LineChart({ values, label }: { values: number[]; label: string }) {
  if (!values.length) return <div className="empty">Belum ada data untuk grafik.</div>
  const width = 640
  const height = 220
  const max = Math.max(...values)
  const min = Math.min(...values)
  const span = max - min || 1
  const points = values.map((value, index) => {
    const x = (index / Math.max(values.length - 1, 1)) * (width - 24) + 12
    const y = height - 20 - ((value - min) / span) * (height - 40)
    return `${x},${y}`
  }).join(' ')
  return (
    <div className="chart" aria-label={label}>
      <svg viewBox={`0 0 ${width} ${height}`} role="img">
        <title>{label}</title>
        <polyline points={points} fill="none" stroke="#2d6a4f" strokeWidth="3" />
      </svg>
    </div>
  )
}

export default function App() {
  const [page, setPage] = useState<Page>('Dashboard')
  const [dashboard, setDashboard] = useState<Dashboard | null>(null)
  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [parameters, setParameters] = useState(defaultParameters)
  const [scenarioId, setScenarioId] = useState('S1')
  const [scenarios, setScenarios] = useState<Scenario[]>([])
  const [comparison, setComparison] = useState<Comparison[]>([])
  const [simulation, setSimulation] = useState<SimulationResponse | null>(null)
  const [evaluation, setEvaluation] = useState<any>(null)
  const [references, setReferences] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  async function refresh() {
    setError('')
    try {
      const [dash, ds, sc, refs] = await Promise.all([
        apiGet<Dashboard>('/api/dashboard'),
        apiGet<Dataset[]>('/api/datasets'),
        apiGet<Scenario[]>('/api/scenarios'),
        apiGet<any[]>('/api/references'),
      ])
      setDashboard(dash)
      setDatasets(ds)
      setScenarios(sc)
      setReferences(refs)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Gagal memuat data.')
    }
  }

  useEffect(() => { void refresh() }, [])

  async function uploadDataset(file: File | undefined) {
    if (!file) return
    setLoading(true)
    setError('')
    setSuccess('')
    try {
      const form = new FormData()
      form.append('name', file.name)
      form.append('file', file)
      const uploaded = await apiUpload<Dataset>('/api/datasets/upload', form)
      const processResponse = await fetch(`${import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'}/api/datasets/${uploaded.id}/process`, { method: 'POST' })
      if (!processResponse.ok) throw new Error('Pemrosesan dataset gagal.')
      setSuccess('Dataset berhasil diunggah dan diproses.')
      await refresh()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unggah dataset gagal.')
    } finally {
      setLoading(false)
    }
  }

  async function runSimulation() {
    setLoading(true)
    setError('')
    setSuccess('')
    try {
      const observed = await apiGet<{ rows: Array<Record<string, unknown>> }>('/api/observed-daily')
      const result = await apiPost<SimulationResponse>('/api/simulation/run', {
        daily_data: observed.rows,
        parameters,
        scenario: { scenario_id: scenarioId, name: scenarioId, ...parameters, description: '' },
      })
      setSimulation(result)
      setSuccess('Simulasi selesai dan hasilnya dapat dilihat pada halaman ini.')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Simulasi gagal.')
    } finally {
      setLoading(false)
    }
  }

  async function runComparison() {
    setLoading(true)
    setError('')
    try {
      const observed = await apiGet<{ rows: Array<Record<string, unknown>> }>('/api/observed-daily')
      const result = await apiPost<{ comparison: Comparison[] }>('/api/scenarios/compare', {
        daily_data: observed.rows,
        parameters,
      })
      setComparison(result.comparison)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Perbandingan skenario gagal.')
    } finally {
      setLoading(false)
    }
  }

  async function runEvaluation() {
    setLoading(true)
    setError('')
    try {
      const observed = await apiGet<{ rows: Array<Record<string, unknown>> }>('/api/observed-daily')
      const [result, report] = await Promise.all([
        apiPost<any>('/api/evaluation/run', { daily_data: observed.rows, parameters }),
        apiGet<any>('/api/evaluation/report').catch(() => null),
      ])
      setEvaluation({ ...result, report })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Evaluasi gagal.')
    } finally {
      setLoading(false)
    }
  }

  function exportCsv(filename: string, rows: Array<Record<string, unknown>>) {
    if (!rows.length) return
    const columns = Object.keys(rows[0])
    const csv = [columns.join(','), ...rows.map(row => columns.map(column => JSON.stringify(row[column] ?? '')).join(','))].join('\n')
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }))
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    link.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">B</span><div><strong>BeverageBiz</strong><small>Analytics</small></div></div>
        <nav aria-label="Navigasi utama">
          {pages.map(item => <button key={item} className={page === item ? 'nav-item active' : 'nav-item'} onClick={() => setPage(item)}>{item}</button>)}
        </nav>
      </aside>
      <main>
        <header className="topbar"><div><span className="eyebrow">Riset Sistem Dinamis</span><h1>{page}</h1></div><button className="secondary" onClick={refresh}>Perbarui data</button></header>
        {error && <div className="alert error" role="alert">{error}</div>}
        {success && <div className="alert success" role="status">{success}</div>}

        {page === 'Dashboard' && (
          dashboard ? <>
            <section className="kpi-grid">
              <article><span>Unit kopi terjual</span><strong>{formatNumber(dashboard.total_coffee_sold)}</strong><small>Data observasi</small></article>
              <article><span>Pendapatan observasi</span><strong>US${formatNumber(dashboard.total_revenue, 2)}</strong><small>{dashboard.total_days} hari</small></article>
              <article><span>Rata-rata penjualan harian</span><strong>{formatNumber(dashboard.avg_daily_sales, 1)}</strong><small>Unit/hari</small></article>
              <article><span>Harga rata-rata</span><strong>US${formatNumber(dashboard.avg_selling_price, 2)}</strong><small>Per unit</small></article>
            </section>
            <section className="grid-two">
              <article className="panel"><h2>Tren penjualan harian</h2><LineChart values={dashboard.daily_sales_trend.map(v => v.units)} label="Unit kopi terjual per hari" /></article>
              <article className="panel"><h2>Tren pendapatan harian</h2><LineChart values={dashboard.daily_revenue_trend.map(v => v.revenue)} label="Pendapatan observasi per hari" /></article>
            </section>
            <p className="meta">Periode observasi: {dashboard.date_range_start} sampai {dashboard.date_range_end}. Semua angka pada dashboard berasal dari dataset Maven Roasters.</p>
          </> : <div className="empty">Data dashboard belum tersedia. Periksa koneksi backend pada port 8000.</div>
        )}

        {page === 'Dataset' && (
          <section className="panel">
            <div className="section-head"><div><h2>Manajemen Dataset</h2><p>Unggah CSV atau XLSX, lalu proses kategori Coffee.</p></div><label className="primary upload"><input type="file" accept=".csv,.xlsx" onChange={event => void uploadDataset(event.target.files?.[0])} />Unggah dataset</label></div>
            {loading && <div className="loading">Memproses…</div>}
            {datasets.length ? <div className="table-wrap"><table><thead><tr><th>Nama</th><th>Status</th><th>Total baris</th><th>Coffee</th><th>Harian</th></tr></thead><tbody>{datasets.map(item => <tr key={item.id}><td>{item.filename}</td><td><span className={`status ${item.status}`}>{item.status}</span></td><td>{item.total_rows}</td><td>{item.coffee_rows ?? '-'}</td><td>{item.daily_rows ?? '-'}</td></tr>)}</tbody></table></div> : <div className="empty">Belum ada dataset unggahan. Dataset bawaan tetap tersedia untuk simulasi.</div>}
          </section>
        )}

        {page === 'Parameter' && (
          <section className="panel">
            <h2>Parameter Bisnis</h2><p className="notice">Parameter berikut merupakan asumsi sementara. Nilai tidak boleh disajikan sebagai data historis Maven Roasters.</p>
            <div className="form-grid">
              {[
                ['material_per_unit','Kebutuhan bahan','unit bahan/unit kopi'],
                ['material_unit_cost','Biaya bahan','USD/unit bahan'],
                ['initial_inventory','Persediaan awal','unit bahan'],
                ['safety_stock','Stok pengaman','unit bahan'],
                ['target_inventory','Target persediaan','unit bahan'],
                ['lead_time','Lead time','hari'],
                ['production_capacity','Kapasitas produksi','unit/hari'],
                ['fixed_operating_cost','Biaya tetap','USD/hari'],
                ['initial_cash','Kas awal','USD'],
              ].map(([key, label, unit]) => <label key={key}>{label}<div className="input-unit"><input type="number" min="0" value={(parameters as any)[key]} onChange={event => setParameters({...parameters, [key]: Number(event.target.value)})}/><span>{unit}</span></div><small>Asumsi sementara</small></label>)}
            </div>
          </section>
        )}

        {page === 'Simulasi' && (
          <section>
            <article className="panel controls"><label>Skenario<select value={scenarioId} onChange={event => setScenarioId(event.target.value)}>{scenarios.map(item => <option key={item.scenario_id} value={item.scenario_id}>{item.scenario_id} — {item.name}</option>)}</select></label><button className="primary" disabled={loading} onClick={runSimulation}>{loading ? 'Menjalankan…' : 'Jalankan simulasi'}</button></article>
            {simulation ? <><section className="kpi-grid"><article><span>Total permintaan</span><strong>{formatNumber(simulation.summary.total_demand)}</strong></article><article><span>Total penjualan</span><strong>{formatNumber(simulation.summary.total_sales)}</strong></article><article><span>Profit simulasi</span><strong>US${formatNumber(simulation.summary.total_profit, 2)}</strong></article><article><span>Saldo kas akhir</span><strong>US${formatNumber(simulation.summary.final_cash, 2)}</strong></article></section><article className="panel"><div className="section-head"><h2>Hasil harian</h2><button className="secondary" onClick={() => exportCsv('hasil-simulasi.csv', simulation.results)}>Ekspor CSV</button></div><div className="table-wrap"><table><thead><tr><th>Tanggal</th><th>Permintaan</th><th>Produksi</th><th>Penjualan</th><th>Stok akhir</th><th>Profit</th></tr></thead><tbody>{simulation.results.slice(0,100).map((row, index) => <tr key={index}><td>{String(row.date)}</td><td>{formatNumber(Number(row.scenario_demand),1)}</td><td>{formatNumber(Number(row.production),1)}</td><td>{formatNumber(Number(row.sales),1)}</td><td>{formatNumber(Number(row.material_inventory_closing),1)}</td><td>US${formatNumber(Number(row.operating_profit),2)}</td></tr>)}</tbody></table></div></article></> : <div className="empty">Pilih skenario dan jalankan simulasi untuk menampilkan hasil aktual.</div>}
          </section>
        )}

        {page === 'Skenario' && (
          <section className="panel"><div className="section-head"><div><h2>Perbandingan Skenario</h2><p>Faktor skenario adalah eksperimen, bukan pengamatan.</p></div><button className="primary" disabled={loading} onClick={runComparison}>{loading ? 'Menghitung…' : 'Bandingkan semua'}</button></div>{comparison.length ? <div className="table-wrap"><table><thead><tr><th>Skenario</th><th>Permintaan</th><th>Penjualan</th><th>Pendapatan</th><th>Profit</th><th>Kas akhir</th><th>Service level</th></tr></thead><tbody>{comparison.map(row => <tr key={row.scenario_id}><td><strong>{row.scenario_id}</strong> — {row.scenario_name}</td><td>{formatNumber(row.total_demand)}</td><td>{formatNumber(row.total_sales)}</td><td>US${formatNumber(row.total_revenue,2)}</td><td>US${formatNumber(row.total_profit,2)}</td><td>US${formatNumber(row.final_cash,2)}</td><td>{formatNumber(row.service_level,1)}%</td></tr>)}</tbody></table></div> : <div className="empty">Jalankan perbandingan untuk memperoleh enam skenario aktual.</div>}</section>
        )}

        {page === 'Evaluasi' && (
          <section className="panel"><div className="section-head"><div><h2>Evaluasi dan Validasi Model</h2><p>Uji konsistensi persamaan, batas, dan perilaku skenario.</p></div><button className="primary" disabled={loading} onClick={runEvaluation}>{loading ? 'Menguji…' : 'Jalankan evaluasi'}</button></div>{evaluation ? <><div className={`evaluation-status ${evaluation.all_passed ? 'pass' : 'fail'}`}>{evaluation.all_passed ? 'Semua pengujian lulus' : 'Ada pengujian yang gagal'} — {evaluation.passed_tests}/{evaluation.total_tests}</div>{evaluation.report?.baseline_adequacy && <div className="kpi-grid"><article><span>Sales MAE</span><strong>{formatNumber(evaluation.report.baseline_adequacy.sales_mae,2)}</strong></article><article><span>Sales RMSE</span><strong>{formatNumber(evaluation.report.baseline_adequacy.sales_rmse,2)}</strong></article><article><span>Correlation</span><strong>{formatNumber(evaluation.report.baseline_adequacy.sales_correlation,3)}</strong></article><article><span>Demand belum terpenuhi</span><strong>{formatNumber(evaluation.report.baseline_adequacy.total_unmet_demand,1)}</strong></article></div>}<h3>Pengujian persamaan</h3><TestTable tests={evaluation.equation_tests}/><h3>Pengujian batas</h3><TestTable tests={evaluation.boundary_tests}/></> : <div className="empty">Evaluasi belum dijalankan.</div>}<p className="notice">Baseline adalah model simulasi, bukan prediksi akurat. Hasil hanya dapat ditafsirkan dengan asumsi parameter operasional yang tercatat.</p></section>
        )}

        {page === 'Referensi' && (
          <section className="panel"><h2>Referensi Penelitian</h2>{references.length ? <div className="reference-list">{references.map((item,index) => <article key={index}><strong>{item.title}</strong><p>{item.authors} ({item.year})</p>{item.url && <a href={item.url} target="_blank" rel="noreferrer">Buka sumber</a>}</article>)}</div> : <div className="reference-list"><article><strong>Panjaitan et al. (2025)</strong><p>Analisis Peningkatan Profit Pada UMK... — pendekatan sistem dinamis, bukan sumber data Maven Roasters.</p><a href="https://jurnal.peneliti.net/index.php/JIWP/article/view/11244" target="_blank" rel="noreferrer">Buka sumber</a></article></div>}</section>
        )}

        {page === 'Laporan' && (
          <section className="panel"><h2>Ekspor Laporan</h2><p>Ekspor hanya dari hasil simulasi atau skenario yang telah dijalankan.</p><div className="actions"><button className="primary" disabled={!simulation} onClick={() => exportCsv('hasil-simulasi.csv', simulation?.results || [])}>Ekspor hasil simulasi</button><button className="secondary" disabled={!comparison.length} onClick={() => exportCsv('perbandingan-skenario.csv', comparison as unknown as Array<Record<string, unknown>>)}>Ekspor skenario</button></div>{!simulation && !comparison.length && <div className="empty">Belum ada hasil untuk diekspor.</div>}</section>
        )}
      </main>
    </div>
  )
}

function TestTable({ tests }: { tests: Record<string, Record<string, boolean>> }) {
  if (!tests) return null
  return <div className="table-wrap"><table><thead><tr><th>Skenario</th><th>Pengujian lulus</th></tr></thead><tbody>{Object.entries(tests).map(([scenario, values]) => { const passed = Object.values(values).filter(Boolean).length; return <tr key={scenario}><td>{scenario}</td><td>{passed}/{Object.keys(values).length}</td></tr> })}</tbody></table></div>
}

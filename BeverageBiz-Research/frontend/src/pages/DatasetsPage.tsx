import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../services/api'
import type { Dataset, DatasetPreview } from '../types'
import { DataTable } from '../components/DataTable'
import { EmptyState, ErrorState, LoadingState } from '../components/Feedback'
import { useAction } from '../hooks/useAction'
import { formatNumber } from '../utils/format'

export function DatasetsPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [selectedId, setSelectedId] = useState('')
  const [preview, setPreview] = useState<DatasetPreview | null>(null)
  const [processedPreview, setProcessedPreview] = useState<Array<Record<string, unknown>>>([])
  const [previewMode, setPreviewMode] = useState<'source' | 'processed'>('source')
  const [loadingPreview, setLoadingPreview] = useState(true)
  const action = useAction()
  const runAction = action.run
  const setActionError = action.setError

  const loadDatasets = useCallback(async () => {
    const records = await api.datasets()
    setDatasets(records)
    if (records.length) setSelectedId(current => current || records[0].id)
  }, [])
  useEffect(() => { void runAction(loadDatasets) }, [runAction, loadDatasets])

  useEffect(() => {
    if (!selectedId) return
    let active = true
    api.previewDataset(selectedId)
      .then(data => { if (active) setPreview(data) })
      .catch(reason => { if (active) setActionError(reason instanceof Error ? reason.message : 'Preview gagal dimuat.') })
      .finally(() => { if (active) setLoadingPreview(false) })
    return () => { active = false }
  }, [selectedId, setActionError])

  useEffect(() => {
    if (!selectedId || previewMode !== 'processed') return
    let active = true
    api.datasetDaily(selectedId)
      .then(data => { if (active) setProcessedPreview(data.rows.slice(0, 20)) })
      .catch(reason => { if (active) setActionError(reason instanceof Error ? reason.message : 'Processed preview gagal dimuat.') })
      .finally(() => { if (active) setLoadingPreview(false) })
    return () => { active = false }
  }, [selectedId, previewMode, setActionError])

  const upload = async (file?: File) => {
    if (!file) return
    const extension = file.name.toLocaleLowerCase().split('.').pop()
    if (extension !== 'csv' && extension !== 'xlsx') {
      action.setError('Format file harus CSV atau XLSX.')
      return
    }
    if (file.size > 10 * 1024 * 1024) {
      action.setError('Ukuran file maksimal 10 MB.')
      return
    }
    await action.run(async () => {
      const created = await api.uploadDataset(file.name, file)
      const processed = await api.processDataset(created.id)
      await loadDatasets()
      setLoadingPreview(true)
      setSelectedId(processed.id)
      return processed
    }, 'Data sumber berhasil diunggah; hasil preprocessing tersimpan terpisah.')
  }

  const previewColumns = useMemo(() => (preview?.columns || []).map(column => ({
    key: column,
    title: column.replaceAll('_', ' '),
  })), [preview?.columns])

  if (action.loading && !datasets.length) return <LoadingState label="Memuat dataset…" />
  if (action.error && !datasets.length) return <ErrorState message={action.error} onRetry={() => void action.run(loadDatasets)} />

  return (
    <div className="page-stack">
      {action.error && <ErrorState message={action.error} />}
      {action.success && <div className="alert alert-success" role="status">{action.success}</div>}
      <section className="panel">
        <div className="panel-heading">
          <div><h2>Dataset sources</h2><p>File mentah dipertahankan, data Coffee bersih dan agregasi harian disimpan sebagai hasil terpisah.</p></div>
          <label className={`button button-primary file-button ${action.loading ? 'disabled' : ''}`}>
            {action.loading ? 'Processing…' : '＋ Upload CSV / XLSX'}
            <input type="file" accept=".csv,.xlsx" disabled={action.loading} onChange={event => { void upload(event.target.files?.[0]); event.currentTarget.value = '' }} />
          </label>
        </div>
        {datasets.length ? <DataTable rows={datasets} pageSize={8} columns={[
          { key: 'filename', title: 'Source file', render: row => <button type="button" className="table-link" onClick={() => { setLoadingPreview(true); setSelectedId(row.id); setPreviewMode('source') }}>{row.filename}</button> },
          { key: 'status', title: 'Processing', render: row => <span className={`status-pill status-${row.status}`}>{row.status}</span> },
          { key: 'total_rows', title: 'Source rows', render: row => formatNumber(row.total_rows) },
          { key: 'total_columns', title: 'Columns', render: row => formatNumber(row.total_columns) },
          { key: 'coffee_rows', title: 'Coffee rows', render: row => formatNumber(row.coffee_rows) },
          { key: 'daily_rows', title: 'Daily rows', render: row => formatNumber(row.daily_rows) },
          { key: 'date_range_start', title: 'Period', render: row => row.date_range_start ? `${row.date_range_start} — ${row.date_range_end}` : '—' },
        ]} /> : <EmptyState title="No datasets registered" detail="Dataset terproses bawaan tidak terdaftar pada database." />}
      </section>
      {selectedId && <section className="panel">
        <div className="panel-heading"><div><h2>Data quality & preview</h2><p>Source mentah dan agregasi preprocessing dapat diperiksa terpisah.</p></div><div className="inline-controls"><button type="button" className={`button ${previewMode === 'source' ? 'button-primary' : 'button-quiet'}`} onClick={() => setPreviewMode('source')}>{preview?.source_representation === 'daily_aggregated' ? 'Available input' : 'Raw source'}</button><button type="button" className={`button ${previewMode === 'processed' ? 'button-primary' : 'button-quiet'}`} onClick={() => { setLoadingPreview(true); setPreviewMode('processed') }}>Processed daily</button></div></div>
        {loadingPreview ? <LoadingState /> : preview ? <>
          {previewMode === 'source' && <><div className="quality-grid">
            <div><span>Rows</span><strong>{formatNumber(preview.row_count)}</strong></div>
            <div><span>Columns</span><strong>{formatNumber(preview.column_count)}</strong></div>
            <div><span>Exact duplicates</span><strong>{formatNumber(preview.duplicate_rows)}</strong></div>
            <div><span>Date range</span><strong className="quality-date">{preview.date_range_start ? `${preview.date_range_start} — ${preview.date_range_end}` : 'Unavailable'}</strong></div>
          </div>
          <div className="missing-summary"><strong>Missing values</strong>{Object.entries(preview.missing_values).filter(([, count]) => count > 0).length
            ? Object.entries(preview.missing_values).filter(([, count]) => count > 0).map(([field, count]) => <span key={field}>{field}: {count}</span>)
            : <span className="quality-good">Tidak ada pada file yang diperiksa</span>}</div>
          </>}
          {previewMode === 'source'
            ? <DataTable rows={preview.preview} columns={previewColumns} pageSize={10} emptyTitle="File kosong" />
            : <DataTable rows={processedPreview} columns={Object.keys(processedPreview[0] || {}).map(column => ({ key: column, title: column.replaceAll('_', ' ') }))} pageSize={10} emptyTitle="Daily result tidak tersedia." />}
        </> : <EmptyState title="Preview tidak tersedia" detail="API tidak memberikan metadata preview untuk dataset ini." />}
      </section>}
    </div>
  )
}

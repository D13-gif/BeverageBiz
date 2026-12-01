import { useMemo, useState } from 'react'

export type TableColumn<Row> = {
  key: string
  title: string
  render?: (row: Row) => React.ReactNode
}

export function DataTable<Row extends object>({
  rows,
  columns,
  pageSize = 10,
  emptyTitle = 'Belum ada data',
}: {
  rows: Row[]
  columns: Array<TableColumn<Row>>
  pageSize?: number
  emptyTitle?: string
}) {
  const [query, setQuery] = useState('')
  const [page, setPage] = useState(0)
  const filtered = useMemo(() => {
    const needle = query.trim().toLocaleLowerCase()
    if (!needle) return rows
    return rows.filter(row => columns.some(column => String((row as Record<string, unknown>)[column.key] ?? '').toLocaleLowerCase().includes(needle)))
  }, [columns, query, rows])
  const pageCount = Math.max(1, Math.ceil(filtered.length / pageSize))
  const visible = filtered.slice(page * pageSize, (page + 1) * pageSize)

  if (!rows.length) return <div className="table-empty">{emptyTitle}</div>
  return (
    <div className="table-shell">
      <div className="table-toolbar">
        <label className="search-field"><span aria-hidden="true">⌕</span><input aria-label="Cari pada tabel" value={query} onChange={event => { setQuery(event.target.value); setPage(0) }} placeholder="Cari…" /></label>
        <span className="table-count">{filtered.length} baris</span>
      </div>
      <div className="table-overflow">
        <table>
          <thead><tr>{columns.map(column => <th key={column.key}>{column.title}</th>)}</tr></thead>
          <tbody>{visible.map((row, index) => <tr key={String((row as Record<string, unknown>).id ?? index)}>{columns.map(column => <td key={column.key}>{column.render ? column.render(row) : String((row as Record<string, unknown>)[column.key] ?? '—')}</td>)}</tr>)}</tbody>
        </table>
      </div>
      <div className="table-pagination">
        <span>Halaman {Math.min(page + 1, pageCount)} dari {pageCount}</span>
        <div><button type="button" className="button button-quiet" disabled={page === 0} onClick={() => setPage(current => Math.max(0, current - 1))}>Sebelumnya</button><button type="button" className="button button-quiet" disabled={page + 1 >= pageCount} onClick={() => setPage(current => Math.min(pageCount - 1, current + 1))}>Berikutnya</button></div>
      </div>
    </div>
  )
}

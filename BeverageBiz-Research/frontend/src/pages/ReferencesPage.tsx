import { useCallback, useEffect, useState } from 'react'
import { api } from '../services/api'
import type { Reference } from '../types'
import { DataTable } from '../components/DataTable'
import { EmptyState, ErrorState, LoadingState } from '../components/Feedback'
import { useAction } from '../hooks/useAction'

type ReferenceForm = Omit<Reference, 'id' | 'created_at'>
const maximumReferenceYear = new Date().getFullYear() + 1
const blankReference: ReferenceForm = {
  title: '',
  authors: '',
  year: null,
  journal: '',
  doi: '',
  url: '',
  supported_variables: '',
  relevance_notes: '',
}

export function ReferencesPage() {
  const [references, setReferences] = useState<Reference[]>([])
  const [editingId, setEditingId] = useState<string | null>(null)
  const [form, setForm] = useState<ReferenceForm>(blankReference)
  const [validation, setValidation] = useState('')
  const action = useAction()
  const runAction = action.run

  const load = useCallback(async () => setReferences(await api.references()), [])
  useEffect(() => { void runAction(load) }, [runAction, load])

  const edit = (reference: Reference) => {
    setEditingId(reference.id)
    setForm({
      title: reference.title,
      authors: reference.authors,
      year: reference.year,
      journal: reference.journal,
      doi: reference.doi,
      url: reference.url,
      supported_variables: reference.supported_variables,
      relevance_notes: reference.relevance_notes,
    })
    setValidation('')
  }

  const reset = () => {
    setEditingId(null)
    setForm(blankReference)
    setValidation('')
  }

  const save = async (event: React.FormEvent) => {
    event.preventDefault()
    if (!form.title.trim()) {
      setValidation('Judul referensi wajib diisi.')
      return
    }
    if (!form.doi?.trim() && !form.url?.trim()) {
      setValidation('Cantumkan DOI atau URL sumber yang dapat diverifikasi.')
      return
    }
    await action.run(async () => {
      if (editingId) await api.updateReference(editingId, form)
      else await api.createReference(form)
      await load()
      reset()
    }, editingId ? 'Referensi berhasil diperbarui.' : 'Referensi berhasil ditambahkan.')
  }

  if (action.loading && !references.length) return <LoadingState label="Memuat referensi…" />
  return (
    <div className="page-stack">
      {action.error && <ErrorState message={action.error} onRetry={() => void action.run(load)} />}
      {action.success && <div className="alert alert-success" role="status">{action.success}</div>}
      <section className="panel">
        <div className="panel-heading"><div><h2>{editingId ? 'Edit reference' : 'Add research reference'}</h2><p>Masukkan metadata dari sumber asli; jangan mengarang DOI, penulis, atau tahun.</p></div></div>
        <form className="reference-form" onSubmit={save}>
          <label className="field field-wide"><span className="field-label">Journal title / article title *</span><input value={form.title} onChange={event => setForm({ ...form, title: event.target.value })} required maxLength={500} /></label>
          <label className="field"><span className="field-label">Authors</span><input value={form.authors || ''} onChange={event => setForm({ ...form, authors: event.target.value })} /></label>
          <label className="field"><span className="field-label">Year</span><input type="number" min="1900" max={maximumReferenceYear} value={form.year ?? ''} onChange={event => setForm({ ...form, year: event.target.value ? Number(event.target.value) : null })} /></label>
          <label className="field"><span className="field-label">Journal / publisher</span><input value={form.journal || ''} onChange={event => setForm({ ...form, journal: event.target.value })} /></label>
          <label className="field"><span className="field-label">DOI</span><input value={form.doi || ''} onChange={event => setForm({ ...form, doi: event.target.value })} placeholder="10.xxxx/xxxxx" /></label>
          <label className="field field-wide"><span className="field-label">Source URL</span><input type="url" value={form.url || ''} onChange={event => setForm({ ...form, url: event.target.value })} placeholder="https://" /></label>
          <label className="field field-wide"><span className="field-label">Supported model variables</span><input value={form.supported_variables || ''} onChange={event => setForm({ ...form, supported_variables: event.target.value })} placeholder="Demand, inventory, material cost…" /></label>
          <label className="field field-wide"><span className="field-label">Relevance notes</span><textarea rows={3} value={form.relevance_notes || ''} onChange={event => setForm({ ...form, relevance_notes: event.target.value })} /></label>
          {validation && <p className="inline-error field-wide">{validation}</p>}
          <div className="form-footer field-wide"><span>DOI atau URL menjadi syarat agar sumber dapat ditelusuri.</span><div className="inline-controls">{editingId && <button type="button" className="button button-quiet" onClick={reset}>Cancel edit</button>}<button type="submit" className="button button-primary" disabled={action.loading}>{action.loading ? 'Saving…' : editingId ? 'Update reference' : 'Add reference'}</button></div></div>
        </form>
      </section>
      <section className="panel">
        <div className="panel-heading"><div><h2>Reference library</h2><p>{references.length} sources saved</p></div></div>
        {references.length ? <DataTable rows={references} columns={[
          { key: 'title', title: 'Title' },
          { key: 'authors', title: 'Authors' },
          { key: 'year', title: 'Year' },
          { key: 'journal', title: 'Journal' },
          { key: 'supported_variables', title: 'Variables' },
          { key: 'id', title: 'Action', render: reference => <button type="button" className="table-link" onClick={() => edit(reference)}>Edit</button> },
        ]} /> : <EmptyState title="No research references" detail="Tambahkan referensi setelah memverifikasi metadata sumber aslinya." />}
      </section>
    </div>
  )
}

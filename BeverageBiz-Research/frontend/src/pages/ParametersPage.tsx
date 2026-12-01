import { useCallback, useEffect, useState } from 'react'
import { api } from '../services/api'
import type { Dashboard, Parameters as ParametersType } from '../types'
import { LoadingState, ErrorState } from '../components/Feedback'
import { useAction } from '../hooks/useAction'
import { parameterFields, validateParameters } from '../utils/validation'
import { formatCurrency, formatNumber } from '../utils/format'

const initialParameters: ParametersType = {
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

export function ParametersPage() {
  const [values, setValues] = useState<ParametersType>(initialParameters)
  const [dashboard, setDashboard] = useState<Dashboard | null>(null)
  const [validation, setValidation] = useState<string[]>([])
  const action = useAction()
  const runAction = action.run

  const load = useCallback(async () => {
    const [defaults, overview] = await Promise.all([api.defaultParameters(), api.dashboard()])
    setValues(defaults)
    setDashboard(overview)
  }, [])
  useEffect(() => { void runAction(load) }, [runAction, load])

  const save = async (event: React.FormEvent) => {
    event.preventDefault()
    const issues = validateParameters(values)
    setValidation(issues)
    if (issues.length) return
    await action.run(async () => {
      const body: ParametersType = { ...values, name: values.name || 'Default business parameters', source: 'Asumsi sementara', is_default: true }
      const saved = values.id
        ? await api.updateParameters(values.id, body)
        : await api.createParameters(body)
      setValues(saved)
      return saved
    }, 'Parameter default berhasil disimpan.')
  }

  if (action.loading && !values.id) return <LoadingState label="Memuat parameter bisnis…" />
  return (
    <div className="page-stack">
      {action.error && <ErrorState message={action.error} onRetry={() => void action.run(load)} />}
      {action.success && <div className="alert alert-success" role="status">{action.success}</div>}
      <section className="panel">
        <div className="panel-heading"><div><h2>Operating assumptions</h2><p>Setiap nilai berikut merupakan asumsi input model, bukan catatan operasi historis.</p></div><span className="tag tag-assumption">Asumsi sementara</span></div>
        <div className="price-reference"><span>Harga jual / unit</span><strong>{formatCurrency(dashboard?.avg_selling_price)}</strong><small>Harga rata-rata tertimbang hasil observasi; simulasi menggunakan harga harian dari dataset.</small></div>
        <form onSubmit={save} noValidate>
          <div className="parameter-grid">
            {parameterFields.map(field => {
              const value = values[field.key]
              return <label className="field" key={field.key}>
                <span className="field-label">{field.label}<span className="unit-label">{field.unit}</span></span>
                <input
                  type="number"
                  required
                  min={field.min}
                  max={field.max}
                  step={field.step}
                  value={typeof value === 'number' ? value : ''}
                  onChange={event => {
                    const number = event.target.value === '' ? Number.NaN : Number(event.target.value)
                    setValues(current => ({ ...current, [field.key]: number }))
                    setValidation([])
                  }}
                  aria-invalid={validation.some(issue => issue.toLocaleLowerCase().includes(field.label.toLocaleLowerCase()))}
                />
              </label>
            })}
          </div>
          {validation.length > 0 && <ul className="validation-list">{validation.map(issue => <li key={issue}>{issue}</li>)}</ul>}
          <div className="form-footer"><span>Model version 1.0 • Satuan finansial USD</span><button type="submit" className="button button-primary" disabled={action.loading}>{action.loading ? 'Saving…' : 'Save parameter set'}</button></div>
        </form>
      </section>
      <section className="panel">
        <div className="panel-heading"><div><h2>Parameter source & units</h2><p>Nilai digunakan dan disimpan sebagai snapshot pada eksperimen.</p></div></div>
        <div className="assumption-list">{[
          ['Biaya bahan baku', formatCurrency(values.material_unit_cost), 'Asumsi sementara'],
          ['Kebutuhan bahan', `${formatNumber(values.material_per_unit, 2)} unit bahan/unit kopi`, 'Asumsi sementara'],
          ['Lead time pemasok', `${formatNumber(values.lead_time)} hari`, 'Asumsi sementara'],
          ['Harga jual rata-rata observasi', formatCurrency(dashboard?.avg_selling_price), 'Data observasi'],
        ].map(([label, value, source]) => <div key={label}><span>{label}</span><strong>{value}</strong><small>{source}</small></div>)}</div>
      </section>
    </div>
  )
}

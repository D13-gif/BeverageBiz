import type { Parameters } from '../types'

export const parameterFields: Array<{
  key: keyof Parameters
  label: string
  unit: string
  min: number
  step: number
  max?: number
}> = [
  { key: 'material_per_unit', label: 'Kebutuhan bahan per kopi', unit: 'unit bahan/unit kopi', min: Number.EPSILON, step: 0.1 },
  { key: 'material_unit_cost', label: 'Biaya bahan baku', unit: 'USD/unit bahan', min: 0, step: 0.01 },
  { key: 'initial_inventory', label: 'Persediaan awal', unit: 'unit bahan', min: 0, step: 1 },
  { key: 'production_capacity', label: 'Kapasitas produksi', unit: 'unit kopi/hari', min: 0, step: 1 },
  { key: 'fixed_operating_cost', label: 'Biaya tetap operasional', unit: 'USD/hari', min: 0, step: 0.01 },
  { key: 'lead_time', label: 'Lead time', unit: 'hari', min: 0, step: 1 },
  { key: 'safety_stock', label: 'Safety stock', unit: 'unit bahan', min: 0, step: 1 },
  { key: 'target_inventory', label: 'Target persediaan', unit: 'unit bahan', min: 0, step: 1 },
  { key: 'initial_cash', label: 'Saldo kas awal', unit: 'USD', min: -1_000_000_000, step: 1 },
]

export function validateParameters(values: Parameters): string[] {
  const issues: string[] = []
  for (const field of parameterFields) {
    const value = values[field.key]
    if (typeof value !== 'number' || !Number.isFinite(value)) {
      issues.push(`${field.label} harus berupa angka finite.`)
    } else if (value < field.min) {
      issues.push(`${field.label} harus minimal ${field.min}.`)
    } else if (field.max !== undefined && value > field.max) {
      issues.push(`${field.label} maksimal ${field.max}.`)
    }
    if (field.key === 'lead_time' && typeof value === 'number' && !Number.isInteger(value)) {
      issues.push('Lead time harus bilangan bulat.')
    }
  }
  return issues
}

export function validateDateRange(start: string, end: string): string | null {
  if (!start || !end) return 'Tanggal awal dan akhir wajib diisi.'
  if (start > end) return 'Tanggal awal harus sebelum atau sama dengan tanggal akhir.'
  return null
}

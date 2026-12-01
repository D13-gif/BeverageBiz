import type {
  Dashboard,
  Dataset,
  DatasetPreview,
  Parameters,
  Reference,
  Scenario,
  ScenarioSummary,
  SimulationResult,
  SimulationRun,
  ValidationReport,
  SensitivityResult,
} from '../types'

const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '')
const API_ORIGIN_LABEL = API_BASE || 'origin aplikasi ini'

export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE}${path}`, init)
  } catch {
    throw new ApiError(`Backend tidak dapat dihubungi di ${API_ORIGIN_LABEL}.`, 0)
  }
  if (!response.ok) throw new ApiError(await responseError(response), response.status)
  return response.json() as Promise<T>
}

async function responseError(response: Response): Promise<string> {
  try {
    const body = await response.json() as { detail?: unknown }
    return typeof body.detail === 'string' ? body.detail : `Permintaan gagal (${response.status}).`
  } catch {
    return `Permintaan gagal (${response.status}).`
  }
}

export const api = {
  dashboard: () => request<Dashboard>('/api/dashboard'),
  datasets: () => request<Dataset[]>('/api/datasets'),
  uploadDataset: (name: string, file: File) => {
    const body = new FormData()
    body.append('name', name)
    body.append('file', file)
    return request<Dataset>('/api/datasets/upload', { method: 'POST', body })
  },
  processDataset: (id: string) =>
    request<Dataset>(`/api/datasets/${encodeURIComponent(id)}/process`, { method: 'POST' }),
  previewDataset: (id: string, limit = 20) =>
    request<DatasetPreview>(`/api/datasets/${encodeURIComponent(id)}/preview?limit=${limit}`),
  datasetDaily: (id: string) =>
    request<{ dataset_id: string; rows: Array<Record<string, unknown>> }>(`/api/datasets/${encodeURIComponent(id)}/daily`),
  defaultParameters: () => request<Parameters>('/api/parameters/default'),
  parameters: () => request<Parameters[]>('/api/parameters'),
  observedDaily: () => request<{ rows: Array<Record<string, unknown>> }>('/api/observed-daily'),
  createParameters: (parameters: Parameters) =>
    request<Parameters>('/api/parameters', jsonPost(parameters)),
  updateParameters: (id: string, parameters: Partial<Parameters>) =>
    request<Parameters>(`/api/parameters/${encodeURIComponent(id)}`, jsonPut(parameters)),
  scenarios: () => request<Scenario[]>('/api/scenarios'),
  simulateSaved: (payload: {
    experiment_id: string
    scenario_id: string
    dataset_id: string
    parameters_id?: string | null
    start_date?: string
    end_date?: string
  }) => request<SimulationRun>('/api/simulation/run-saved', jsonPost(payload)),
  simulate: (payload: {
    daily_data: Array<Record<string, unknown>>
    parameters: Parameters
    scenario: Scenario
    start_date?: string
    end_date?: string
  }) => request<{
    results: import('../types').SimulationResult[]
    metadata: Record<string, unknown>
    summary: Record<string, unknown>
  }>('/api/simulation/run', jsonPost(payload)),
  simulationRuns: () => request<SimulationRun[]>('/api/simulation/runs'),
  simulationRun: (id: string) =>
    request<SimulationRun>(`/api/simulation/${encodeURIComponent(id)}`),
  simulationResults: (id: string) =>
    request<SimulationResult[]>(`/api/simulation/${encodeURIComponent(id)}/results`),
  compareScenarios: (payload: {
    daily_data: Array<Record<string, unknown>>
    parameters: Parameters
    start_date?: string
    end_date?: string
  }) => request<{ comparison: ScenarioSummary[]; detailed_comparison: Array<Record<string, unknown>> }>(
    '/api/scenarios/compare',
    jsonPost(payload),
  ),
  evaluate: (payload: {
    daily_data: Array<Record<string, unknown>>
    parameters: Parameters
    start_date?: string
    end_date?: string
  }) => request<ValidationReport>('/api/evaluation/run', jsonPost(payload)),
  evaluationReport: () => request<Record<string, unknown>>('/api/evaluation/report'),
  sensitivity: (payload: {
    daily_data: Array<Record<string, unknown>>
    parameters: Parameters
    scenario: Scenario
    parameter_name: string
    parameter_values: number[]
  }) => request<{ results: SensitivityResult[] }>('/api/sensitivity', jsonPost(payload)),
  references: () => request<Reference[]>('/api/references'),
  createReference: (reference: Omit<Reference, 'id' | 'created_at'>) =>
    request<Reference>('/api/references', jsonPost(reference)),
  updateReference: (id: string, reference: Partial<Omit<Reference, 'id' | 'created_at'>>) =>
    request<Reference>(`/api/references/${encodeURIComponent(id)}`, jsonPut(reference)),
  exportRuns: async (runIds: string[], format: 'csv' | 'json' | 'excel' = 'csv') => {
    let response: Response
    try {
      response = await fetch(`${API_BASE}/api/reports/export`, jsonPost({
        run_ids: runIds,
        format,
        include_daily: true,
        include_summary: true,
      }))
    } catch {
      throw new ApiError(`Backend tidak dapat dihubungi di ${API_ORIGIN_LABEL}.`, 0)
    }
    if (!response.ok) throw new ApiError(await responseError(response), response.status)
    return response.blob()
  },
}

function jsonPost(body: unknown): RequestInit {
  return { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }
}

function jsonPut(body: unknown): RequestInit {
  return { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }
}

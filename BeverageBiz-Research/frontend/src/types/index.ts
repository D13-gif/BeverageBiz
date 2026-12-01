export type PageId =
  | 'dashboard'
  | 'datasets'
  | 'parameters'
  | 'simulation'
  | 'scenarios'
  | 'evaluation'
  | 'references'
  | 'reports'

export type Dashboard = {
  total_coffee_sold: number
  total_revenue: number
  avg_daily_sales: number
  avg_selling_price: number
  date_range_start: string
  date_range_end: string
  total_days: number
  top_products: Array<{ product: string; units_sold: number; revenue: number }>
  daily_sales_trend: Array<{ date: string; units: number }>
  daily_revenue_trend: Array<{ date: string; revenue: number }>
  sales_by_day_of_week: Record<string, number>
  sales_by_hour: Record<string, number>
}

export type Dataset = {
  id: string
  name: string
  filename: string
  total_rows: number | null
  total_columns: number | null
  date_range_start: string | null
  date_range_end: string | null
  coffee_rows: number | null
  daily_rows: number | null
  status: string
  created_at: string
}

export type DatasetPreview = {
  dataset_id: string
  source_representation: 'raw_transactions' | 'daily_aggregated'
  row_count: number
  column_count: number
  columns: string[]
  missing_values: Record<string, number>
  duplicate_rows: number
  date_range_start: string | null
  date_range_end: string | null
  preview: Array<Record<string, unknown>>
}

export type Parameters = {
  id?: string
  name?: string
  description?: string | null
  material_per_unit: number
  material_unit_cost: number
  initial_inventory: number
  safety_stock: number
  target_inventory: number
  lead_time: number
  production_capacity: number
  fixed_operating_cost: number
  initial_cash: number
  demand_factor: number
  material_cost_factor: number
  is_default?: boolean
  source?: string | null
  created_at?: string
  updated_at?: string
}

export type Scenario = {
  id?: string
  scenario_id?: string
  name: string
  demand_factor: number
  material_cost_factor: number
  description: string | null
  is_predefined?: boolean
  created_at?: string
}

export type SimulationRun = {
  id: string
  experiment_id: string
  scenario_id: string
  dataset_id: string
  parameters_id: string | null
  start_date: string | null
  end_date: string | null
  num_days: number | null
  total_demand: number | null
  total_production: number | null
  total_sales: number | null
  total_revenue: number | null
  total_variable_cost: number | null
  total_fixed_cost: number | null
  total_profit: number | null
  avg_daily_profit: number | null
  final_inventory: number | null
  avg_inventory: number | null
  capacity_shortage_days: number | null
  inventory_shortage_days: number | null
  service_level: number | null
  final_cash: number | null
  model_version: string
  execution_time_seconds: number | null
  status: string
  created_at: string
  parameters_snapshot?: Parameters | null
  scenario_snapshot?: Scenario | null
}

export type SimulationResult = {
  id?: number
  run_id?: string
  date: string
  demand_observed: number
  scenario_demand: number
  production: number
  sales: number
  selling_price: number
  revenue: number
  material_inventory_opening: number
  material_purchases: number
  material_usage: number
  material_inventory_closing: number
  variable_material_cost: number
  fixed_operating_cost: number
  total_operating_cost: number
  operating_profit: number
  cash_opening: number
  purchase_cash_outflow: number
  sales_cash_inflow: number
  fixed_cost_cash_outflow: number
  cash_closing: number
  capacity_limited: boolean
  inventory_limited: boolean
  unmet_demand: number
}

export type SimulationResponse = {
  results: SimulationResult[]
  metadata: Record<string, unknown>
  summary: Record<string, number | string>
}

export type ScenarioSummary = {
  scenario_id: string
  scenario_name: string
  total_demand: number
  total_production: number
  total_sales: number
  total_revenue: number
  total_variable_material_cost: number
  total_fixed_operating_cost: number
  total_profit: number
  avg_daily_profit: number
  final_inventory: number
  avg_inventory: number
  shortage_days: number
  service_level: number
  final_cash: number
  num_days: number
}

export type Reference = {
  id: string
  title: string
  authors: string | null
  year: number | null
  journal: string | null
  doi: string | null
  url: string | null
  supported_variables: string | null
  relevance_notes: string | null
  created_at: string
}

export type ValidationReport = {
  all_passed: boolean
  total_tests: number
  passed_tests: number
  equation_tests: Record<string, Record<string, boolean>>
  boundary_tests: Record<string, Record<string, boolean>>
  behavioral_tests: Record<string, boolean>
}

export type SensitivityResult = {
  [key: string]: string | number
  total_profit: number
  service_level: number
  final_cash: number
}

# Frontend-to-Backend Contract Audit

This mapping was verified against `backend/app/main.py`, `backend/app/models.py`,
`backend/app/schemas.py`, and `frontend/src/api.ts` before frontend refactoring.

| Page | Existing endpoint | Request / response used | Contract gap |
|---|---|---|---|
| Dashboard | `GET /api/dashboard` | `DashboardSummary`: observed sales/revenue, daily series, period | Does not provide costs, profit, or latest saved run. Those values must come from persisted simulation runs, not inferred from sales. |
| Dataset | `GET /api/datasets`, `POST /api/datasets/upload`, `POST /api/datasets/{id}/process`, `GET /api/datasets/{id}/preview`, `GET /api/datasets/{id}/daily` | Dataset metadata; upload uses multipart `name` + `file`; preview returns row/column counts, missing values, duplicates, date span, and bounded rows | Preview and quality endpoints were added after documenting this gap. |
| Parameters | `GET /api/parameters`, `GET /api/parameters/default`, `POST /api/parameters`, `PUT /api/parameters/{id}` | Business parameter records | No selling-price parameter; simulation uses the observed daily `average_price`. |
| Simulation | `POST /api/simulation/run` | `daily_data`, `parameters`, `scenario`, optional date range; returns daily `results`, `metadata`, `summary` | Does not persist this run. `POST /api/simulation/run-saved` persists only runs associated with a database dataset. |
| Scenarios | `GET /api/scenarios`, `POST /api/scenarios`, `POST /api/scenarios/compare` | Scenario list or comparison + detailed comparison | Comparison accepts only predefined scenario IDs. |
| Evaluation | `POST /api/evaluation/run`, `GET /api/evaluation/report`, `POST /api/sensitivity` | Validation booleans; report metrics; sensitivity results | There is no separate unit-validation endpoint; parameter checks are performed by the simulation validation contract. |
| References | `GET /api/references`, `POST /api/references`, `PUT /api/references/{id}` | `ReferenceResponse`, create/update schema fields | Edit endpoint was added after documenting this gap. |
| Reports | `GET /api/simulation/runs`, `GET /api/simulation/{id}`, `GET /api/simulation/{id}/results`, `POST /api/reports/export` | Persisted run summaries, daily outputs, `run_ids`, format, include flags; file response | Run history endpoint and parameter/scenario snapshots were added. |

## Backend additions justified by this audit

Only the following missing contracts are required to satisfy the requested UI:

1. Dataset preview and quality summary endpoints, without changing the model or source data.
2. `PUT /api/references/{id}` matching the existing reference schema.
3. `GET /api/simulation/runs` to list persisted experiment summaries.
4. Persisting parameter/scenario snapshots with experiment records using additive database columns.

The application seeds the processed built-in dataset, default parameter set, and predefined scenarios as database records so saved runs can link to them. No system-dynamics equation or simulation calculation is changed by these API additions.

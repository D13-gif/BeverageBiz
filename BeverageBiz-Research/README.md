# BeverageBiz Analytics

## Overview
Research project for dynamic system modeling and simulation of coffee shop profitability using Maven Roasters transaction data (Jan-Jun 2023).

**Research Title:** *Pemodelan dan Simulasi Sistem Dinamis Pengaruh Fluktuasi Permintaan dan Biaya Bahan Baku terhadap Profitabilitas Kedai Kopi Menggunakan Data Transaksi Maven Roasters*

## Project Structure
```
BeverageBiz-Research/
├── dataset/
│   ├── raw/
│   │   └── coffee_original.xlsx           # Raw Kaggle dataset
│   ├── processed/
│   │   ├── coffee_transaction_clean.csv   # Cleaned Coffee transactions (58,416 rows)
│   │   └── coffee_daily_dataset.csv       # Daily aggregated data (181 days)
│   └── README.md                          # Dataset documentation
├── notebooks/
│   ├── 01_data_preparation.ipynb          # Data cleaning & exploration ✓
│   ├── 02_system_dynamics_model.ipynb     # Dynamic system model (next)
│   └── 03_model_evaluation.ipynb          # Model evaluation (next)
├── research/
│   ├── research_variables.md              # Variable definitions ✓
│   ├── model_equations.md                 # Mathematical equations ✓
│   ├── cld_sfd.md                         # CLD & SFD diagrams ✓
│   └── parameter_sources.md               # Parameter sources ✓
├── results/
│   ├── figures/                           # Charts & visualizations
│   ├── tables/                            # Summary tables
│   └── simulation_runs/                   # Scenario outputs
└── README.md                              # This file
```

## Phase Status

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Dataset audit, cleaning, daily aggregation, exploration | ✅ Complete |
| 2 | Dynamic system model implementation | ✅ Complete |
| 3 | Model evaluation & 6 scenarios | ✅ Complete |
| 4 | Backend API (FastAPI) | 🔄 In progress |
| 5 | Frontend (React/TypeScript) | ⏳ Pending |
| 6 | Integration & testing | ⏳ Pending |
| 7 | Deployment (Vercel) | ⏳ Pending |

## Dataset Summary
- **Source:** Coffee Shop Sales – Maven Roasters (Kaggle)
- **Period:** 2023-01-01 to 2023-06-30 (181 days)
- **Locations:** 3 stores in NYC (Hell's Kitchen, Astoria, Lower Manhattan)
- **Coffee Transactions:** 58,416 (39% of total)
- **Total Coffee Units Sold:** 89,250
- **Total Coffee Revenue:** $269,952.45
- **Avg Daily Sales:** 493 units

## Key Files Generated (Phase 1)
1. `dataset/processed/coffee_transaction_clean.csv` - Cleaned transaction data with derived features
2. `dataset/processed/coffee_daily_dataset.csv` - Daily aggregated time series
3. `notebooks/01_data_preparation.ipynb` - Complete reproducible notebook
4. `research/research_variables.md` - Variable definitions (observation, parameters, simulation)
5. `research/model_equations.md` - Complete mathematical model with validation rules
6. `research/cld_sfd.md` - Causal Loop Diagram & Stock-Flow Diagram
7. `research/parameter_sources.md` - Parameter documentation with sources/status
8. `dataset/README.md` - Dataset documentation

## Next Steps (Phase 2)
1. Implement simulation engine in Python (modular structure per Section 8.1)
2. Create `02_system_dynamics_model.ipynb` with:
   - Parameter configuration
   - Simulation functions (demand, production, inventory, finance)
   - Baseline run validation
3. Run 6 experimental scenarios (Section 7)
4. Create `03_model_evaluation.ipynb` with:
   - Unit tests (Section 9.2-9.4)
   - Sensitivity analysis (Section 9.6)
   - Baseline vs observed comparison (Section 9.5)

## Requirements
- Python 3.11+
- pandas, numpy, matplotlib, seaborn, openpyxl
- Jupyter Notebook/Lab

## Run Phase 1 Notebook
```bash
cd BeverageBiz-Research/notebooks
jupyter notebook 01_data_preparation.ipynb
```

## Jalankan Aplikasi

Backend:
```bash
cd BeverageBiz-Research/backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Frontend:
```bash
cd BeverageBiz-Research/frontend
npm install
npm run dev
```

Pengujian:
```bash
cd BeverageBiz-Research/backend
python -m pytest -q

cd ../frontend
npm run build
```

## Research Compliance
- All observation data separated from assumptions
- Parameters labeled with source/status (no fabricated values)
- Mathematical equations documented before implementation
- Reproducible notebook with actual data (no dummy data)
- Unit tests planned for all equations

## License
Academic research project. Dataset subject to Kaggle terms. Raw data not redistributed.
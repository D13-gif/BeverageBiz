"""
FastAPI Application for BeverageBiz Analytics Backend API.

Provides endpoints for dynamic system simulation, scenario comparison,
sensitivity analysis, validation, dataset management, and reporting.
"""
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional, Any
import uuid
import io
import json
from pathlib import Path
import os

# Import database
from app.database import init_db, get_db, SessionLocal
from sqlalchemy.orm import Session

# Import schemas
from app.schemas import (
    DatasetCreate, DatasetResponse,
    ParametersCreate, ParametersUpdate, ParametersResponse,
    ScenarioCreate, ScenarioResponse,
    SimulationRunCreate, SimulationRunResponse,
    SimulationResultResponse,
    ReferenceCreate, ReferenceUpdate, ReferenceResponse,
    DashboardSummary,
    ExportRequest,
)

# Import simulation engine
from app.simulation import (
    SimulationParameters,
    ScenarioConfig,
    DEFAULT_SCENARIOS,
    run_simulation,
    calculate_scenario_summary,
    run_all_scenarios,
    compare_scenarios,
    sensitivity_analysis,
    get_scenario_config,
    create_custom_scenario,
    run_all_validations,
)

# Import API models
from app.models import (
    SimulationParametersModel,
    ScenarioConfigModel,
    SimulationRequest,
    CompareScenariosRequest,
    SensitivityRequest,
    SimulationResponse,
    ComparisonResponse,
    SensitivityResponse,
    ValidationResponse,
    ScenarioListResponse,
    HealthResponse,
    ErrorResponse,
    SimulationMetadataModel,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("Starting BeverageBiz Analytics API...")
    init_db()
    seed_project_defaults()
    yield
    # Shutdown
    print("Shutting down BeverageBiz Analytics API...")


app = FastAPI(
    title="BeverageBiz Analytics API",
    description="Dynamic system simulation API for coffee shop profitability analysis",
    version="1.0.0",
    lifespan=lifespan,
)


def seed_project_defaults():
    """Make the packaged processed dataset and predefined scenarios addressable in DB."""
    from app.schemas import Dataset, Scenario, BusinessParameters

    daily_path = Path(__file__).resolve().parents[2] / "dataset" / "processed" / "coffee_daily_dataset.csv"
    if not daily_path.exists():
        return

    db = SessionLocal()
    try:
        if not db.query(Dataset).filter(Dataset.id == "builtin-coffee-2023").first():
            daily_df = pd.read_csv(daily_path)
            db.add(Dataset(
                id="builtin-coffee-2023",
                name="Maven Roasters Coffee (processed)",
                filename="coffee_daily_dataset.csv",
                file_path=str(daily_path),
                total_rows=149116,
                total_columns=11,
                date_range_start=pd.to_datetime(daily_df["date"].min()).date(),
                date_range_end=pd.to_datetime(daily_df["date"].max()).date(),
                coffee_rows=58416,
                daily_rows=len(daily_df),
                status="processed",
            ))

        for scenario in DEFAULT_SCENARIOS.values():
            if not db.query(Scenario).filter(Scenario.id == scenario.scenario_id).first():
                db.add(Scenario(
                    id=scenario.scenario_id,
                    name=scenario.name,
                    demand_factor=scenario.demand_factor,
                    material_cost_factor=scenario.material_cost_factor,
                    description=scenario.description,
                    is_predefined=True,
                ))

        if not db.query(BusinessParameters).filter(BusinessParameters.id == "builtin-default").first():
            defaults = SimulationParameters()
            db.add(BusinessParameters(
                id="builtin-default",
                name="Parameter bawaan (asumsi sementara)",
                description="Nilai awal model; bukan data operasional aktual.",
                **defaults.to_dict(),
                source="asumsi sementara",
                is_default=True,
            ))
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# Kompatibilitas dengan kontrak API rules.md (/api).
# Semua route dapat diakses melalui prefix /api maupun route asli.
@app.middleware("http")
async def api_prefix_compatibility(request, call_next):
    if request.url.path.startswith("/api/"):
        request.scope["path"] = request.url.path[4:]
        request.scope["raw_path"] = request.scope["path"].encode("utf-8")
    return await call_next(request)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "CORS_ALLOWED_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000",
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)


def convert_params_to_simulation(params: Optional[SimulationParametersModel]) -> SimulationParameters:
    """Convert API model to simulation parameters."""
    if params is None:
        return SimulationParameters()

    return SimulationParameters(
        material_per_unit=params.material_per_unit,
        material_unit_cost=params.material_unit_cost,
        initial_inventory=params.initial_inventory,
        safety_stock=params.safety_stock,
        target_inventory=params.target_inventory,
        lead_time=params.lead_time,
        production_capacity=params.production_capacity,
        fixed_operating_cost=params.fixed_operating_cost,
        initial_cash=params.initial_cash,
        demand_factor=params.demand_factor,
        material_cost_factor=params.material_cost_factor,
    )


def convert_scenario_to_simulation(scenario: Optional[ScenarioConfigModel]) -> ScenarioConfig:
    """Convert API model to simulation scenario."""
    if scenario is None:
        return DEFAULT_SCENARIOS["S1"]

    return ScenarioConfig(
        scenario_id=scenario.scenario_id,
        name=scenario.name,
        demand_factor=scenario.demand_factor,
        material_cost_factor=scenario.material_cost_factor,
        description=scenario.description,
    )


def dataframe_to_records(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Convert DataFrame to list of dicts with proper type handling."""
    df = df.copy()

    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.strftime('%Y-%m-%d')
        elif pd.api.types.is_timedelta64_dtype(df[col]):
            df[col] = df[col].dt.total_seconds()

    df = df.where(pd.notnull(df), None)
    return df.to_dict(orient="records")


def resolve_daily_dataset_path(dataset) -> Optional[Path]:
    """Resolve the processed daily CSV from a dataset upload record."""
    if not dataset.file_path:
        return None
    coffee_path = Path(dataset.file_path)
    candidates = [
        coffee_path.with_name(coffee_path.stem.replace("_coffee_transaction_clean", "_coffee_daily_dataset") + ".csv"),
        coffee_path.parent / f"{dataset.id}_coffee_daily_dataset.csv",
        coffee_path.with_name("coffee_daily_dataset.csv"),
        coffee_path,
    ]
    for candidate in candidates:
        if candidate.exists():
            if candidate.name.endswith("_coffee_daily_dataset.csv") or candidate.name == "coffee_daily_dataset.csv":
                return candidate
    return None


def decode_snapshot(snapshot: Optional[str]) -> Optional[Dict[str, Any]]:
    return json.loads(snapshot) if snapshot else None


# ============================================================
# HEALTH ENDPOINT
# ============================================================
@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.now().isoformat()
    )


# ============================================================
# DASHBOARD ENDPOINT
# ============================================================
@app.get("/dashboard", response_model=DashboardSummary, tags=["Dashboard"])
async def get_dashboard_summary(db: Session = Depends(get_db)):
    """Get dashboard summary from the latest processed dataset."""
    from app.schemas import Dataset

    # Get the latest processed dataset
    dataset = db.query(Dataset).filter(Dataset.status == "processed").order_by(Dataset.created_at.desc()).first()

    if dataset:
        daily_path = resolve_daily_dataset_path(dataset)
        if not daily_path:
            raise HTTPException(status_code=404, detail="Dataset file not found.")
        daily_df = pd.read_csv(daily_path)
    else:
        built_in_path = Path(__file__).resolve().parents[2] / "dataset" / "processed" / "coffee_daily_dataset.csv"
        if not built_in_path.exists():
            raise HTTPException(status_code=404, detail="No processed dataset found.")
        daily_df = pd.read_csv(built_in_path)

    daily_df["date"] = pd.to_datetime(daily_df["date"])

    # Calculate summary metrics
    total_coffee_sold = daily_df["demand_observed"].sum()
    total_revenue = daily_df["revenue_observed"].sum()
    avg_daily_sales = daily_df["demand_observed"].mean()
    avg_selling_price = total_revenue / total_coffee_sold if total_coffee_sold else 0.0

    # Top products (from transaction data if available)
    top_products = [
        {"product": "Coffee", "units_sold": float(total_coffee_sold), "revenue": float(total_revenue)}
    ]

    # Daily trends
    daily_sales_trend = [
        {"date": row["date"].strftime("%Y-%m-%d"), "units": float(row["demand_observed"])}
        for _, row in daily_df.iterrows()
    ]
    daily_revenue_trend = [
        {"date": row["date"].strftime("%Y-%m-%d"), "revenue": float(row["revenue_observed"])}
        for _, row in daily_df.iterrows()
    ]

    # Sales by day of week
    sales_by_dow = daily_df.groupby("day_of_week")["demand_observed"].sum().to_dict()
    sales_by_dow_ordered = {day: sales_by_dow.get(day, 0) for day in
                            ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}

    # Dataset harian tidak menyimpan distribusi per jam.
    sales_by_hour = {}

    return DashboardSummary(
        total_coffee_sold=float(total_coffee_sold),
        total_revenue=float(total_revenue),
        avg_daily_sales=float(avg_daily_sales),
        avg_selling_price=float(avg_selling_price),
        date_range_start=daily_df["date"].min().strftime("%Y-%m-%d"),
        date_range_end=daily_df["date"].max().strftime("%Y-%m-%d"),
        total_days=len(daily_df),
        top_products=top_products,
        daily_sales_trend=daily_sales_trend,
        daily_revenue_trend=daily_revenue_trend,
        sales_by_day_of_week=sales_by_dow_ordered,
        sales_by_hour=sales_by_hour,
    )


# ============================================================
# DATASET ENDPOINTS
# ============================================================
@app.get("/observed-daily", tags=["Datasets"])
async def get_observed_daily_data(db: Session = Depends(get_db)):
    """Serve the active processed daily dataset or the built-in processed dataset."""
    from app.schemas import Dataset

    dataset = db.query(Dataset).filter(Dataset.status == "processed").order_by(Dataset.created_at.desc()).first()
    if dataset:
        daily_path = resolve_daily_dataset_path(dataset)
    else:
        daily_path = Path(__file__).resolve().parents[2] / "dataset" / "processed" / "coffee_daily_dataset.csv"
    if not daily_path or not daily_path.exists():
        raise HTTPException(status_code=404, detail="Processed daily dataset not found")

    daily_df = pd.read_csv(daily_path)
    daily_df["date"] = pd.to_datetime(daily_df["date"])
    return {"rows": dataframe_to_records(daily_df)}


@app.get("/datasets", response_model=List[DatasetResponse], tags=["Datasets"])
async def list_datasets(db: Session = Depends(get_db)):
    """List all datasets."""
    from app.schemas import Dataset
    datasets = db.query(Dataset).order_by(Dataset.created_at.desc()).all()
    return [DatasetResponse(
        id=d.id,
        name=d.name,
        filename=d.filename,
        total_rows=d.total_rows,
        total_columns=d.total_columns,
        date_range_start=d.date_range_start.isoformat() if d.date_range_start else None,
        date_range_end=d.date_range_end.isoformat() if d.date_range_end else None,
        coffee_rows=d.coffee_rows,
        daily_rows=d.daily_rows,
        status=d.status,
        created_at=d.created_at.isoformat()
    ) for d in datasets]


@app.post("/datasets/upload", response_model=DatasetResponse, tags=["Datasets"])
async def upload_dataset(
    file: UploadFile = File(...),
    name: str = Form(...),
    db: Session = Depends(get_db)
):
    """Upload and validate a new dataset."""
    if os.getenv("VERCEL") == "1":
        raise HTTPException(
            status_code=503,
            detail="Dataset uploads require durable object storage, which is not configured for this deployment.",
        )
    from app.schemas import Dataset
    allowed_extensions = (".csv", ".xlsx")
    filename_lower = file.filename.lower()
    if not filename_lower.endswith(allowed_extensions):
        raise HTTPException(status_code=400, detail="File must be CSV or XLSX")

    content = await file.read()
    max_upload_bytes = int(os.getenv("MAX_UPLOAD_BYTES", "10485760"))
    if len(content) > max_upload_bytes:
        raise HTTPException(status_code=413, detail="File exceeds upload size limit")

    try:
        if filename_lower.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        else:
            df = pd.read_excel(io.BytesIO(content), engine="openpyxl")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"File content could not be read: {exc}")

    df.columns = [str(column).strip().lower().replace(" ", "_") for column in df.columns]
    required_columns = [
        "transaction_id", "transaction_date", "transaction_time",
        "transaction_qty", "store_id", "store_location",
        "product_id", "unit_price", "product_category",
        "product_type", "product_detail"
    ]
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise HTTPException(status_code=400, detail=f"Missing required columns: {missing}")

    upload_dir = Path(__file__).resolve().parents[2] / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_filename = f"{uuid.uuid4().hex}_{Path(file.filename).name}"
    file_path = upload_dir / stored_filename
    file_path.write_bytes(content)

    dataset = Dataset(
        name=name,
        filename=file.filename,
        file_path=str(file_path),
        total_rows=len(df),
        total_columns=len(df.columns),
        date_range_start=None,
        date_range_end=None,
        coffee_rows=None,
        daily_rows=None,
        status="uploaded"
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)

    return DatasetResponse(
        id=dataset.id,
        name=dataset.name,
        filename=dataset.filename,
        total_rows=dataset.total_rows,
        total_columns=dataset.total_columns,
        date_range_start=None,
        date_range_end=None,
        coffee_rows=None,
        daily_rows=None,
        status=dataset.status,
        created_at=dataset.created_at.isoformat()
    )


@app.get("/datasets/{dataset_id}", response_model=DatasetResponse, tags=["Datasets"])
async def get_dataset(dataset_id: str, db: Session = Depends(get_db)):
    """Get dataset details."""
    from app.schemas import Dataset
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return DatasetResponse(
        id=dataset.id,
        name=dataset.name,
        filename=dataset.filename,
        total_rows=dataset.total_rows,
        total_columns=dataset.total_columns,
        date_range_start=dataset.date_range_start.isoformat() if dataset.date_range_start else None,
        date_range_end=dataset.date_range_end.isoformat() if dataset.date_range_end else None,
        coffee_rows=dataset.coffee_rows,
        daily_rows=dataset.daily_rows,
        status=dataset.status,
        created_at=dataset.created_at.isoformat()
    )


def load_dataset_source(dataset):
    if not dataset.file_path or not Path(dataset.file_path).exists():
        raise HTTPException(status_code=404, detail="Dataset source file not found")
    source_path = Path(dataset.file_path)
    if source_path.suffix.lower() == ".csv":
        return pd.read_csv(source_path)
    return pd.read_excel(source_path, engine="openpyxl")


@app.get("/datasets/{dataset_id}/preview", tags=["Datasets"])
async def preview_dataset(dataset_id: str, limit: int = 20, db: Session = Depends(get_db)):
    """Return bounded source preview and data-quality metadata."""
    from app.schemas import Dataset

    if limit < 1 or limit > 100:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 100")
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    df = load_dataset_source(dataset)
    missing = {str(column): int(count) for column, count in df.isna().sum().items()}
    date_column = "transaction_date" if "transaction_date" in df.columns else "date" if "date" in df.columns else None
    valid_dates = pd.to_datetime(df[date_column], errors="coerce").dropna() if date_column else pd.Series(dtype="datetime64[ns]")
    return {
        "dataset_id": dataset_id,
        "source_representation": "daily_aggregated" if "demand_observed" in df.columns else "raw_transactions",
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "columns": [str(column) for column in df.columns],
        "missing_values": missing,
        "duplicate_rows": int(df.duplicated().sum()),
        "date_range_start": valid_dates.min().date().isoformat() if not valid_dates.empty else None,
        "date_range_end": valid_dates.max().date().isoformat() if not valid_dates.empty else None,
        "preview": dataframe_to_records(df.head(limit)),
    }


@app.get("/datasets/{dataset_id}/daily", tags=["Datasets"])
async def get_daily_dataset(dataset_id: str, db: Session = Depends(get_db)):
    """Return the processed daily Coffee dataset for API clients."""
    from app.schemas import Dataset

    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    if dataset.status != "processed":
        raise HTTPException(status_code=409, detail="Dataset must be processed before use")

    daily_path = resolve_daily_dataset_path(dataset)
    if not daily_path:
        raise HTTPException(status_code=404, detail="Processed daily dataset not found")

    daily_df = pd.read_csv(daily_path)
    daily_df["date"] = pd.to_datetime(daily_df["date"])
    return {"dataset_id": dataset_id, "rows": dataframe_to_records(daily_df)}


@app.post("/datasets/{dataset_id}/process", response_model=DatasetResponse, tags=["Datasets"])
async def process_dataset(dataset_id: str, db: Session = Depends(get_db)):
    """Process dataset: filter Coffee category and create daily aggregation."""
    from app.schemas import Dataset

    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    if not dataset.file_path or not Path(dataset.file_path).exists():
        raise HTTPException(status_code=400, detail="Uploaded file is not available")

    try:
        source_path = Path(dataset.file_path)
        if source_path.suffix.lower() == ".csv":
            df = pd.read_csv(source_path)
        else:
            df = pd.read_excel(source_path, engine="openpyxl")

        df.columns = [str(column).strip().lower().replace(" ", "_") for column in df.columns]
        required = [
            "transaction_id", "transaction_date", "transaction_time", "transaction_qty",
            "store_id", "store_location", "product_id", "unit_price",
            "product_category", "product_type", "product_detail",
        ]
        missing = [column for column in required if column not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
        df["transaction_qty"] = pd.to_numeric(df["transaction_qty"], errors="coerce")
        df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
        if df["transaction_date"].isna().all():
            raise ValueError("No valid transaction dates")
        df = df[df["transaction_date"].notna()]
        df = df[(df["transaction_qty"] > 0) & (df["unit_price"] > 0)]
        df = df.drop_duplicates()

        df["revenue"] = df["transaction_qty"] * df["unit_price"]
        df["day_of_week"] = df["transaction_date"].dt.day_name()
        df["month"] = df["transaction_date"].dt.month
        df["hour"] = pd.to_datetime(df["transaction_time"].astype(str), format="%H:%M:%S", errors="coerce").dt.hour

        coffee = df[df["product_category"].astype(str).str.strip().str.lower() == "coffee"].copy()
        if coffee.empty:
            raise ValueError("Dataset contains no Coffee category transactions")

        coffee["date"] = coffee["transaction_date"].dt.normalize()
        daily = coffee.groupby("date", as_index=False).agg(
            demand_observed=("transaction_qty", "sum"),
            revenue_observed=("revenue", "sum"),
            transaction_count=("transaction_id", "count"),
        )
        daily["average_price"] = daily["revenue_observed"] / daily["demand_observed"]
        daily["day_of_week"] = daily["date"].dt.day_name()
        daily["day_index"] = (daily["date"] - daily["date"].min()).dt.days
        full_dates = pd.DataFrame({"date": pd.date_range(daily["date"].min(), daily["date"].max(), freq="D")})
        daily = full_dates.merge(daily, on="date", how="left")
        daily["demand_observed"] = daily["demand_observed"].fillna(0)
        daily["revenue_observed"] = daily["revenue_observed"].fillna(0)
        daily["transaction_count"] = daily["transaction_count"].fillna(0).astype(int)
        daily["average_price"] = daily["average_price"].ffill().fillna(daily["average_price"].bfill())
        daily["day_of_week"] = daily["date"].dt.day_name()
        daily["day_index"] = (daily["date"] - daily["date"].min()).dt.days

        processed_dir = source_path.parent
        coffee_path = processed_dir / f"{dataset_id}_coffee_transaction_clean.csv"
        daily_path = processed_dir / f"{dataset_id}_coffee_daily_dataset.csv"
        coffee.to_csv(coffee_path, index=False)
        daily.to_csv(daily_path, index=False)

        dataset.status = "processed"
        dataset.coffee_rows = len(coffee)
        dataset.daily_rows = len(daily)
        dataset.date_range_start = coffee["transaction_date"].min().date()
        dataset.date_range_end = coffee["transaction_date"].max().date()
        db.commit()
    except ValueError as exc:
        dataset.status = "failed"
        db.commit()
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        dataset.status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Dataset processing error: {exc}")

    return DatasetResponse(
        id=dataset.id,
        name=dataset.name,
        filename=dataset.filename,
        total_rows=dataset.total_rows,
        total_columns=dataset.total_columns,
        date_range_start=dataset.date_range_start.isoformat(),
        date_range_end=dataset.date_range_end.isoformat(),
        coffee_rows=dataset.coffee_rows,
        daily_rows=dataset.daily_rows,
        status=dataset.status,
        created_at=dataset.created_at.isoformat()
    )


# ============================================================
# PARAMETERS ENDPOINTS
# ============================================================
@app.get("/parameters", response_model=List[ParametersResponse], tags=["Parameters"])
async def list_parameters(db: Session = Depends(get_db)):
    """List all parameter sets."""
    from app.schemas import BusinessParameters
    params = db.query(BusinessParameters).order_by(BusinessParameters.created_at.desc()).all()
    return [ParametersResponse(
        id=p.id,
        name=p.name,
        description=p.description,
        material_per_unit=p.material_per_unit,
        material_unit_cost=p.material_unit_cost,
        initial_inventory=p.initial_inventory,
        safety_stock=p.safety_stock,
        target_inventory=p.target_inventory,
        lead_time=p.lead_time,
        production_capacity=p.production_capacity,
        fixed_operating_cost=p.fixed_operating_cost,
        initial_cash=p.initial_cash,
        demand_factor=p.demand_factor,
        material_cost_factor=p.material_cost_factor,
        is_default=p.is_default,
        source=p.source,
        created_at=p.created_at.isoformat(),
        updated_at=p.updated_at.isoformat()
    ) for p in params]


@app.post("/parameters", response_model=ParametersResponse, tags=["Parameters"])
async def create_parameters(param: ParametersCreate, db: Session = Depends(get_db)):
    """Create new parameter set."""
    from app.schemas import BusinessParameters

    if param.is_default:
        db.query(BusinessParameters).filter(BusinessParameters.is_default == True).update({"is_default": False})

    db_param = BusinessParameters(
        name=param.name,
        description=param.description,
        material_per_unit=param.material_per_unit,
        material_unit_cost=param.material_unit_cost,
        initial_inventory=param.initial_inventory,
        safety_stock=param.safety_stock,
        target_inventory=param.target_inventory,
        lead_time=param.lead_time,
        production_capacity=param.production_capacity,
        fixed_operating_cost=param.fixed_operating_cost,
        initial_cash=param.initial_cash,
        demand_factor=param.demand_factor,
        material_cost_factor=param.material_cost_factor,
        source=param.source,
        is_default=param.is_default,
    )
    db.add(db_param)
    db.commit()
    db.refresh(db_param)

    return ParametersResponse(
        id=db_param.id,
        name=db_param.name,
        description=db_param.description,
        material_per_unit=db_param.material_per_unit,
        material_unit_cost=db_param.material_unit_cost,
        initial_inventory=db_param.initial_inventory,
        safety_stock=db_param.safety_stock,
        target_inventory=db_param.target_inventory,
        lead_time=db_param.lead_time,
        production_capacity=db_param.production_capacity,
        fixed_operating_cost=db_param.fixed_operating_cost,
        initial_cash=db_param.initial_cash,
        demand_factor=db_param.demand_factor,
        material_cost_factor=db_param.material_cost_factor,
        is_default=db_param.is_default,
        source=db_param.source,
        created_at=db_param.created_at.isoformat(),
        updated_at=db_param.updated_at.isoformat()
    )


@app.get("/parameters/default", response_model=ParametersResponse, tags=["Parameters"])
async def default_parameters_route(db: Session = Depends(get_db)):
    return await get_default_parameters(db)


@app.get("/parameters/{param_id}", response_model=ParametersResponse, tags=["Parameters"])
async def get_parameters(param_id: str, db: Session = Depends(get_db)):
    """Get parameter set by ID."""
    from app.schemas import BusinessParameters
    param = db.query(BusinessParameters).filter(BusinessParameters.id == param_id).first()
    if not param:
        raise HTTPException(status_code=404, detail="Parameters not found")
    return ParametersResponse(
        id=param.id,
        name=param.name,
        description=param.description,
        material_per_unit=param.material_per_unit,
        material_unit_cost=param.material_unit_cost,
        initial_inventory=param.initial_inventory,
        safety_stock=param.safety_stock,
        target_inventory=param.target_inventory,
        lead_time=param.lead_time,
        production_capacity=param.production_capacity,
        fixed_operating_cost=param.fixed_operating_cost,
        initial_cash=param.initial_cash,
        demand_factor=param.demand_factor,
        material_cost_factor=param.material_cost_factor,
        is_default=param.is_default,
        source=param.source,
        created_at=param.created_at.isoformat(),
        updated_at=param.updated_at.isoformat()
    )


@app.put("/parameters/{param_id}", response_model=ParametersResponse, tags=["Parameters"])
async def update_parameters(param_id: str, param: ParametersUpdate, db: Session = Depends(get_db)):
    """Update parameter set."""
    from app.schemas import BusinessParameters
    db_param = db.query(BusinessParameters).filter(BusinessParameters.id == param_id).first()
    if not db_param:
        raise HTTPException(status_code=404, detail="Parameters not found")

    update_data = param.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_param, field, value)

    db_param.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_param)

    return ParametersResponse(
        id=db_param.id,
        name=db_param.name,
        description=db_param.description,
        material_per_unit=db_param.material_per_unit,
        material_unit_cost=db_param.material_unit_cost,
        initial_inventory=db_param.initial_inventory,
        safety_stock=db_param.safety_stock,
        target_inventory=db_param.target_inventory,
        lead_time=db_param.lead_time,
        production_capacity=db_param.production_capacity,
        fixed_operating_cost=db_param.fixed_operating_cost,
        initial_cash=db_param.initial_cash,
        demand_factor=db_param.demand_factor,
        material_cost_factor=db_param.material_cost_factor,
        is_default=db_param.is_default,
        source=db_param.source,
        created_at=db_param.created_at.isoformat(),
        updated_at=db_param.updated_at.isoformat()
    )


async def get_default_parameters(db: Session = Depends(get_db)):
    """Get default simulation parameters."""
    from app.schemas import BusinessParameters
    param = db.query(BusinessParameters).filter(BusinessParameters.is_default == True).first()
    if not param:
        # Return built-in defaults
        default = SimulationParameters()
        return ParametersResponse(
            id="default",
            name="Default Parameters",
            description="Built-in default parameters",
            material_per_unit=default.material_per_unit,
            material_unit_cost=default.material_unit_cost,
            initial_inventory=default.initial_inventory,
            safety_stock=default.safety_stock,
            target_inventory=default.target_inventory,
            lead_time=default.lead_time,
            production_capacity=default.production_capacity,
            fixed_operating_cost=default.fixed_operating_cost,
            initial_cash=default.initial_cash,
            demand_factor=default.demand_factor,
            material_cost_factor=default.material_cost_factor,
            is_default=True,
            source="built-in",
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
    return ParametersResponse(
        id=param.id,
        name=param.name,
        description=param.description,
        material_per_unit=param.material_per_unit,
        material_unit_cost=param.material_unit_cost,
        initial_inventory=param.initial_inventory,
        safety_stock=param.safety_stock,
        target_inventory=param.target_inventory,
        lead_time=param.lead_time,
        production_capacity=param.production_capacity,
        fixed_operating_cost=param.fixed_operating_cost,
        initial_cash=param.initial_cash,
        demand_factor=param.demand_factor,
        material_cost_factor=param.material_cost_factor,
        is_default=param.is_default,
        source=param.source,
        created_at=param.created_at.isoformat(),
        updated_at=param.updated_at.isoformat()
    )


# ============================================================
# SCENARIOS ENDPOINTS
# ============================================================
@app.get("/scenarios", response_model=List[ScenarioResponse], tags=["Scenarios"])
async def list_scenarios(db: Session = Depends(get_db)):
    """List all available scenarios."""
    from app.schemas import Scenario
    scenarios = db.query(Scenario).all()

    # If no scenarios in DB, return predefined
    if not scenarios:
        return [ScenarioResponse(
            id=s.scenario_id,
            name=s.name,
            demand_factor=s.demand_factor,
            material_cost_factor=s.material_cost_factor,
            description=s.description,
            is_predefined=True,
            created_at=datetime.now().isoformat()
        ) for s in DEFAULT_SCENARIOS.values()]

    return [ScenarioResponse(
        id=s.id,
        name=s.name,
        demand_factor=s.demand_factor,
        material_cost_factor=s.material_cost_factor,
        description=s.description,
        is_predefined=s.is_predefined,
        created_at=s.created_at.isoformat()
    ) for s in scenarios]


@app.post("/scenarios", response_model=ScenarioResponse, tags=["Scenarios"])
async def create_scenario(scenario: ScenarioCreate, db: Session = Depends(get_db)):
    """Create custom scenario."""
    from app.schemas import Scenario
    db_scenario = Scenario(
        id=scenario.id,
        name=scenario.name,
        demand_factor=scenario.demand_factor,
        material_cost_factor=scenario.material_cost_factor,
        description=scenario.description,
        is_predefined=False
    )
    db.add(db_scenario)
    db.commit()
    db.refresh(db_scenario)
    return ScenarioResponse(
        id=db_scenario.id,
        name=db_scenario.name,
        demand_factor=db_scenario.demand_factor,
        material_cost_factor=db_scenario.material_cost_factor,
        description=db_scenario.description,
        is_predefined=db_scenario.is_predefined,
        created_at=db_scenario.created_at.isoformat()
    )


@app.get("/scenarios/{scenario_id}", response_model=ScenarioResponse, tags=["Scenarios"])
async def get_scenario(scenario_id: str, db: Session = Depends(get_db)):
    """Get a specific scenario configuration by ID."""
    from app.schemas import Scenario
    scenario = db.query(Scenario).filter(Scenario.id == scenario_id).first()
    if scenario:
        return ScenarioResponse(
            id=scenario.id,
            name=scenario.name,
            demand_factor=scenario.demand_factor,
            material_cost_factor=scenario.material_cost_factor,
            description=scenario.description,
            is_predefined=scenario.is_predefined,
            created_at=scenario.created_at.isoformat()
        )

    # Check predefined
    try:
        scenario = get_scenario_config(scenario_id)
        return ScenarioResponse(
            id=scenario.scenario_id,
            name=scenario.name,
            demand_factor=scenario.demand_factor,
            material_cost_factor=scenario.material_cost_factor,
            description=scenario.description,
            is_predefined=True,
            created_at=datetime.now().isoformat()
        )
    except ValueError:
        raise HTTPException(status_code=404, detail="Scenario not found")


# ============================================================
# SIMULATION ENDPOINTS
# ============================================================
@app.post("/simulation/run", response_model=SimulationResponse, tags=["Simulation"])
async def run_single_simulation(request: SimulationRequest):
    """
    Run a single scenario simulation.

    Requires daily aggregated data with columns:
    - date: Date string (YYYY-MM-DD)
    - demand_observed: Observed demand (units)
    - revenue_observed: Observed revenue (USD)
    - average_price: Average selling price (USD)
    - day_of_week: Day of week (0-6)
    - day_index: Sequential day index
    """
    try:
        daily_df = pd.DataFrame(request.daily_data)

        required_cols = ["date", "demand_observed", "revenue_observed", "average_price"]
        for col in required_cols:
            if col not in daily_df.columns:
                raise HTTPException(
                    status_code=400,
                    detail=f"Missing required column: {col}"
                )

        daily_df["date"] = pd.to_datetime(daily_df["date"])

        parameters = convert_params_to_simulation(request.parameters)
        scenario = convert_scenario_to_simulation(request.scenario)

        parameters.validate()

        results_df, metadata = run_simulation(
            daily_data=daily_df,
            parameters=parameters,
            scenario=scenario,
            start_date=request.start_date,
            end_date=request.end_date,
        )

        summary = calculate_scenario_summary(results_df, metadata)
        results = dataframe_to_records(results_df)

        return SimulationResponse(
            results=results,
            metadata=SimulationMetadataModel(**metadata.to_dict()),
            summary=summary,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation error: {str(e)}")


@app.post("/simulation/run-saved", response_model=SimulationRunResponse, tags=["Simulation"])
async def run_saved_simulation(
    request: SimulationRunCreate,
    db: Session = Depends(get_db)
):
    """Run simulation with saved dataset and parameters, store results in database."""
    from app.schemas import Dataset, BusinessParameters, SimulationRun, SimulationResult, Scenario as ScenarioModel

    # Get dataset
    dataset = db.query(Dataset).filter(Dataset.id == request.dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    # Load daily data
    daily_path = resolve_daily_dataset_path(dataset)
    if not daily_path:
        raise HTTPException(status_code=400, detail="Daily dataset not available")
    daily_df = pd.read_csv(daily_path)
    daily_df["date"] = pd.to_datetime(daily_df["date"])

    # Get parameters
    if request.parameters_id:
        params_obj = db.query(BusinessParameters).filter(BusinessParameters.id == request.parameters_id).first()
        if not params_obj:
            raise HTTPException(status_code=404, detail="Parameters not found")
        parameters = SimulationParameters(
            material_per_unit=params_obj.material_per_unit,
            material_unit_cost=params_obj.material_unit_cost,
            initial_inventory=params_obj.initial_inventory,
            safety_stock=params_obj.safety_stock,
            target_inventory=params_obj.target_inventory,
            lead_time=params_obj.lead_time,
            production_capacity=params_obj.production_capacity,
            fixed_operating_cost=params_obj.fixed_operating_cost,
            initial_cash=params_obj.initial_cash,
            demand_factor=params_obj.demand_factor,
            material_cost_factor=params_obj.material_cost_factor,
        )
    else:
        parameters = SimulationParameters()

    # Get scenario
    scenario_row = db.query(ScenarioModel).filter(ScenarioModel.id == request.scenario_id).first()
    if scenario_row:
        scenario = ScenarioConfig(
            scenario_id=scenario_row.id,
            name=scenario_row.name,
            demand_factor=scenario_row.demand_factor,
            material_cost_factor=scenario_row.material_cost_factor,
            description=scenario_row.description or "",
        )
    else:
        scenario = get_scenario_config(request.scenario_id)

    # Run simulation
    import time
    start_time = time.time()
    results_df, metadata = run_simulation(
        daily_data=daily_df,
        parameters=parameters,
        scenario=scenario,
        start_date=request.start_date,
        end_date=request.end_date,
    )
    execution_time = time.time() - start_time

    # Calculate summary
    summary = calculate_scenario_summary(results_df, metadata)

    # Save simulation run
    run = SimulationRun(
        experiment_id=request.experiment_id,
        scenario_id=request.scenario_id,
        dataset_id=request.dataset_id,
        parameters_id=request.parameters_id,
        start_date=pd.to_datetime(request.start_date).date() if request.start_date else daily_df["date"].min().date(),
        end_date=pd.to_datetime(request.end_date).date() if request.end_date else daily_df["date"].max().date(),
        num_days=len(results_df),
        total_demand=summary.get("total_demand"),
        total_production=summary.get("total_production"),
        total_sales=summary.get("total_sales"),
        total_revenue=summary.get("total_revenue"),
        total_variable_cost=summary.get("total_variable_material_cost"),
        total_fixed_cost=summary.get("total_fixed_operating_cost"),
        total_profit=summary.get("total_profit"),
        avg_daily_profit=summary.get("avg_daily_profit"),
        final_inventory=summary.get("final_inventory"),
        avg_inventory=summary.get("avg_inventory"),
        capacity_shortage_days=int(summary.get("shortage_days", 0)),
        inventory_shortage_days=int(summary.get("shortage_days", 0)),
        service_level=summary.get("service_level"),
        final_cash=summary.get("final_cash"),
        execution_time_seconds=execution_time,
        parameters_snapshot=json.dumps(parameters.to_dict()),
        scenario_snapshot=json.dumps(scenario.to_dict()),
    )
    db.add(run)
    db.flush()

    # Save daily results
    for _, row in results_df.iterrows():
        result = SimulationResult(
            run_id=run.id,
            date=row["date"],
            day_index=row.get("day_index"),
            demand_observed=row.get("demand_observed"),
            scenario_demand=row.get("scenario_demand"),
            production=row.get("production"),
            sales=row.get("sales"),
            selling_price=row.get("selling_price"),
            revenue=row.get("revenue"),
            material_inventory_opening=row.get("material_inventory_opening"),
            material_purchases=row.get("material_purchases"),
            material_usage=row.get("material_usage"),
            material_inventory_closing=row.get("material_inventory_closing"),
            variable_material_cost=row.get("variable_material_cost"),
            fixed_operating_cost=row.get("fixed_operating_cost"),
            total_operating_cost=row.get("total_operating_cost"),
            operating_profit=row.get("operating_profit"),
            cash_opening=row.get("cash_opening"),
            purchase_cash_outflow=row.get("purchase_cash_outflow"),
            sales_cash_inflow=row.get("sales_cash_inflow"),
            fixed_cost_cash_outflow=row.get("fixed_cost_cash_outflow"),
            cash_closing=row.get("cash_closing"),
            capacity_limited=row.get("capacity_limited", False),
            inventory_limited=row.get("inventory_limited", False),
            unmet_demand=row.get("unmet_demand"),
        )
        db.add(result)

    db.commit()
    db.refresh(run)

    return SimulationRunResponse(
        id=run.id,
        experiment_id=run.experiment_id,
        scenario_id=run.scenario_id,
        dataset_id=run.dataset_id,
        parameters_id=run.parameters_id,
        start_date=run.start_date.isoformat() if run.start_date else None,
        end_date=run.end_date.isoformat() if run.end_date else None,
        num_days=run.num_days,
        total_demand=run.total_demand,
        total_production=run.total_production,
        total_sales=run.total_sales,
        total_revenue=run.total_revenue,
        total_variable_cost=run.total_variable_cost,
        total_fixed_cost=run.total_fixed_cost,
        total_profit=run.total_profit,
        avg_daily_profit=run.avg_daily_profit,
        final_inventory=run.final_inventory,
        avg_inventory=run.avg_inventory,
        capacity_shortage_days=run.capacity_shortage_days,
        inventory_shortage_days=run.inventory_shortage_days,
        service_level=run.service_level,
        final_cash=run.final_cash,
        model_version=run.model_version,
        execution_time_seconds=run.execution_time_seconds,
        status=run.status,
        created_at=run.created_at.isoformat(),
        parameters_snapshot=decode_snapshot(run.parameters_snapshot),
        scenario_snapshot=decode_snapshot(run.scenario_snapshot),
    )


@app.get("/simulation/runs", response_model=List[SimulationRunResponse], tags=["Simulation"])
async def list_simulation_runs(limit: int = 50, db: Session = Depends(get_db)):
    """List recent persisted runs for the report history page."""
    from app.schemas import SimulationRun

    if limit < 1 or limit > 200:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 200")
    runs = db.query(SimulationRun).order_by(SimulationRun.created_at.desc()).limit(limit).all()
    return [
        SimulationRunResponse(
            id=run.id,
            experiment_id=run.experiment_id,
            scenario_id=run.scenario_id,
            dataset_id=run.dataset_id,
            parameters_id=run.parameters_id,
            start_date=run.start_date.isoformat() if run.start_date else None,
            end_date=run.end_date.isoformat() if run.end_date else None,
            num_days=run.num_days,
            total_demand=run.total_demand,
            total_production=run.total_production,
            total_sales=run.total_sales,
            total_revenue=run.total_revenue,
            total_variable_cost=run.total_variable_cost,
            total_fixed_cost=run.total_fixed_cost,
            total_profit=run.total_profit,
            avg_daily_profit=run.avg_daily_profit,
            final_inventory=run.final_inventory,
            avg_inventory=run.avg_inventory,
            capacity_shortage_days=run.capacity_shortage_days,
            inventory_shortage_days=run.inventory_shortage_days,
            service_level=run.service_level,
            final_cash=run.final_cash,
            model_version=run.model_version,
            execution_time_seconds=run.execution_time_seconds,
            status=run.status,
            created_at=run.created_at.isoformat(),
            parameters_snapshot=decode_snapshot(run.parameters_snapshot),
            scenario_snapshot=decode_snapshot(run.scenario_snapshot),
        )
        for run in runs
    ]


@app.get("/simulation/{run_id}", response_model=SimulationRunResponse, tags=["Simulation"])
async def get_simulation_run(run_id: str, db: Session = Depends(get_db)):
    """Get simulation run metadata."""
    from app.schemas import SimulationRun
    run = db.query(SimulationRun).filter(SimulationRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Simulation run not found")
    return SimulationRunResponse(
        id=run.id,
        experiment_id=run.experiment_id,
        scenario_id=run.scenario_id,
        dataset_id=run.dataset_id,
        parameters_id=run.parameters_id,
        start_date=run.start_date.isoformat() if run.start_date else None,
        end_date=run.end_date.isoformat() if run.end_date else None,
        num_days=run.num_days,
        total_demand=run.total_demand,
        total_production=run.total_production,
        total_sales=run.total_sales,
        total_revenue=run.total_revenue,
        total_variable_cost=run.total_variable_cost,
        total_fixed_cost=run.total_fixed_cost,
        total_profit=run.total_profit,
        avg_daily_profit=run.avg_daily_profit,
        final_inventory=run.final_inventory,
        avg_inventory=run.avg_inventory,
        capacity_shortage_days=run.capacity_shortage_days,
        inventory_shortage_days=run.inventory_shortage_days,
        service_level=run.service_level,
        final_cash=run.final_cash,
        model_version=run.model_version,
        execution_time_seconds=run.execution_time_seconds,
        status=run.status,
        created_at=run.created_at.isoformat(),
        parameters_snapshot=decode_snapshot(run.parameters_snapshot),
        scenario_snapshot=decode_snapshot(run.scenario_snapshot),
    )


@app.get("/simulation/{run_id}/results", response_model=List[SimulationResultResponse], tags=["Simulation"])
async def get_simulation_results(run_id: str, db: Session = Depends(get_db)):
    """Get daily results for a simulation run."""
    from app.schemas import SimulationResult
    results = db.query(SimulationResult).filter(SimulationResult.run_id == run_id).order_by(SimulationResult.date).all()
    if not results:
        raise HTTPException(status_code=404, detail="No results found for this run")
    return [SimulationResultResponse(
        id=r.id,
        run_id=r.run_id,
        date=r.date.isoformat(),
        day_index=r.day_index,
        demand_observed=r.demand_observed,
        scenario_demand=r.scenario_demand,
        production=r.production,
        sales=r.sales,
        selling_price=r.selling_price,
        revenue=r.revenue,
        material_inventory_opening=r.material_inventory_opening,
        material_purchases=r.material_purchases,
        material_usage=r.material_usage,
        material_inventory_closing=r.material_inventory_closing,
        variable_material_cost=r.variable_material_cost,
        fixed_operating_cost=r.fixed_operating_cost,
        total_operating_cost=r.total_operating_cost,
        operating_profit=r.operating_profit,
        cash_opening=r.cash_opening,
        purchase_cash_outflow=r.purchase_cash_outflow,
        sales_cash_inflow=r.sales_cash_inflow,
        fixed_cost_cash_outflow=r.fixed_cost_cash_outflow,
        cash_closing=r.cash_closing,
        capacity_limited=r.capacity_limited,
        inventory_limited=r.inventory_limited,
        unmet_demand=r.unmet_demand
    ) for r in results]


@app.post("/scenarios/compare", response_model=ComparisonResponse, tags=["Simulation"])
async def compare_scenarios_endpoint(request: CompareScenariosRequest):
    """
    Compare multiple scenarios side-by-side.

    Returns both summary comparison and detailed percentage changes vs baseline.
    """
    try:
        daily_df = pd.DataFrame(request.daily_data)

        required_cols = ["date", "demand_observed", "revenue_observed", "average_price"]
        for col in required_cols:
            if col not in daily_df.columns:
                raise HTTPException(
                    status_code=400,
                    detail=f"Missing required column: {col}"
                )

        daily_df["date"] = pd.to_datetime(daily_df["date"])

        parameters = convert_params_to_simulation(request.parameters)
        parameters.validate()

        if request.scenario_ids:
            scenarios_to_run = {sid: DEFAULT_SCENARIOS[sid] for sid in request.scenario_ids if sid in DEFAULT_SCENARIOS}
            if not scenarios_to_run:
                raise HTTPException(status_code=400, detail="No valid scenario IDs provided")
        else:
            scenarios_to_run = DEFAULT_SCENARIOS

        results_dict, metadata_dict, comparison_df = run_all_scenarios(
            daily_data=daily_df,
            parameters=parameters,
            scenarios=scenarios_to_run,
            start_date=request.start_date,
            end_date=request.end_date,
        )

        detailed_df = compare_scenarios(comparison_df, baseline_scenario_id="S1")

        return ComparisonResponse(
            comparison=dataframe_to_records(comparison_df),
            detailed_comparison=dataframe_to_records(detailed_df),
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comparison error: {str(e)}")


@app.post("/sensitivity", response_model=SensitivityResponse, tags=["Analysis"])
async def run_sensitivity_analysis(request: SensitivityRequest):
    """
    Run sensitivity analysis on a single parameter.

    Valid parameters:
    - material_per_unit
    - material_unit_cost
    - initial_inventory
    - safety_stock
    - target_inventory
    - lead_time
    - production_capacity
    - fixed_operating_cost
    - initial_cash
    - demand_factor
    - material_cost_factor
    """
    try:
        daily_df = pd.DataFrame(request.daily_data)

        required_cols = ["date", "demand_observed", "revenue_observed", "average_price"]
        for col in required_cols:
            if col not in daily_df.columns:
                raise HTTPException(
                    status_code=400,
                    detail=f"Missing required column: {col}"
                )

        daily_df["date"] = pd.to_datetime(daily_df["date"])

        parameters = convert_params_to_simulation(request.parameters)
        scenario = convert_scenario_to_simulation(request.scenario)

        parameters.validate()

        results_df = sensitivity_analysis(
            daily_data=daily_df,
            base_parameters=parameters,
            base_scenario=scenario,
            parameter_name=request.parameter_name,
            parameter_values=request.parameter_values,
            start_date=request.start_date,
            end_date=request.end_date,
        )

        return SensitivityResponse(
            results=dataframe_to_records(results_df)
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sensitivity analysis error: {str(e)}")


@app.get("/evaluation/report", tags=["Evaluation"])
async def get_evaluation_report():
    """Return the existing model-evaluation report generated from project data."""
    report_path = Path(__file__).resolve().parents[2] / "results" / "simulation_runs" / "model_evaluation_report.json"
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Evaluation report not found")
    with report_path.open("r", encoding="utf-8") as report_file:
        return json.load(report_file)


@app.post("/evaluation/run", response_model=ValidationResponse, tags=["Evaluation"])
async def run_evaluation(request: CompareScenariosRequest):
    """
    Run all validation tests across scenarios.

    Tests include:
    - Equation tests (mass balance, financial consistency, inventory dynamics)
    - Boundary tests (non-negative values, capacity limits, logical bounds)
    - Behavioral tests (demand response, cost response, inventory policy, cash flow)
    """
    try:
        daily_df = pd.DataFrame(request.daily_data)

        required_cols = ["date", "demand_observed", "revenue_observed", "average_price"]
        for col in required_cols:
            if col not in daily_df.columns:
                raise HTTPException(
                    status_code=400,
                    detail=f"Missing required column: {col}"
                )

        daily_df["date"] = pd.to_datetime(daily_df["date"])

        parameters = convert_params_to_simulation(request.parameters)
        parameters.validate()

        if request.scenario_ids:
            scenarios_to_run = {sid: DEFAULT_SCENARIOS[sid] for sid in request.scenario_ids if sid in DEFAULT_SCENARIOS}
            if not scenarios_to_run:
                raise HTTPException(status_code=400, detail="No valid scenario IDs provided")
        else:
            scenarios_to_run = DEFAULT_SCENARIOS

        results_dict, _, _ = run_all_scenarios(
            daily_data=daily_df,
            parameters=parameters,
            scenarios=scenarios_to_run,
            start_date=request.start_date,
            end_date=request.end_date,
        )

        validation_report = run_all_validations(results_dict, baseline_scenario_id="S1")

        return ValidationResponse(**validation_report)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation error: {str(e)}")


# ============================================================
# REFERENCES ENDPOINTS
# ============================================================
@app.get("/references", response_model=List[ReferenceResponse], tags=["References"])
async def list_references(db: Session = Depends(get_db)):
    """List all research references."""
    from app.schemas import ResearchReference
    refs = db.query(ResearchReference).order_by(ResearchReference.created_at.desc()).all()
    return [ReferenceResponse(
        id=r.id,
        title=r.title,
        authors=r.authors,
        year=r.year,
        journal=r.journal,
        doi=r.doi,
        url=r.url,
        supported_variables=r.supported_variables,
        relevance_notes=r.relevance_notes,
        created_at=r.created_at.isoformat()
    ) for r in refs]


@app.post("/references", response_model=ReferenceResponse, tags=["References"])
async def create_reference(reference: ReferenceCreate, db: Session = Depends(get_db)):
    """Add a new research reference."""
    from app.schemas import ResearchReference
    ref = ResearchReference(
        title=reference.title,
        authors=reference.authors,
        year=reference.year,
        journal=reference.journal,
        doi=reference.doi,
        url=reference.url,
        supported_variables=reference.supported_variables,
        relevance_notes=reference.relevance_notes,
    )
    db.add(ref)
    db.commit()
    db.refresh(ref)
    return ReferenceResponse(
        id=ref.id,
        title=ref.title,
        authors=ref.authors,
        year=ref.year,
        journal=ref.journal,
        doi=ref.doi,
        url=ref.url,
        supported_variables=ref.supported_variables,
        relevance_notes=ref.relevance_notes,
        created_at=ref.created_at.isoformat()
    )


@app.put("/references/{reference_id}", response_model=ReferenceResponse, tags=["References"])
async def update_reference(
    reference_id: str,
    reference: ReferenceUpdate,
    db: Session = Depends(get_db),
):
    """Update an existing research reference."""
    from app.schemas import ResearchReference

    ref = db.query(ResearchReference).filter(ResearchReference.id == reference_id).first()
    if not ref:
        raise HTTPException(status_code=404, detail="Reference not found")

    updates = reference.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="At least one field must be provided")
    for field, value in updates.items():
        setattr(ref, field, value)
    db.commit()
    db.refresh(ref)
    return ReferenceResponse(
        id=ref.id,
        title=ref.title,
        authors=ref.authors,
        year=ref.year,
        journal=ref.journal,
        doi=ref.doi,
        url=ref.url,
        supported_variables=ref.supported_variables,
        relevance_notes=ref.relevance_notes,
        created_at=ref.created_at.isoformat(),
    )


# ============================================================
# REPORTS/EXPORT ENDPOINTS
# ============================================================
@app.post("/reports/export", tags=["Reports"])
async def export_report(request: ExportRequest, db: Session = Depends(get_db)):
    """Export simulation results as CSV, JSON, or Excel."""
    from app.schemas import SimulationRun, SimulationResult

    runs = db.query(SimulationRun).filter(SimulationRun.id.in_(request.run_ids)).all()
    if not runs:
        raise HTTPException(status_code=404, detail="No runs found")

    # Prepare data
    summary_data = []
    daily_data = []

    for run in runs:
        summary_data.append({
            "run_id": run.id,
            "experiment_id": run.experiment_id,
            "scenario_id": run.scenario_id,
            "dataset_id": run.dataset_id,
            "start_date": run.start_date.isoformat() if run.start_date else None,
            "end_date": run.end_date.isoformat() if run.end_date else None,
            "num_days": run.num_days,
            "total_demand": run.total_demand,
            "total_production": run.total_production,
            "total_sales": run.total_sales,
            "total_revenue": run.total_revenue,
            "total_variable_cost": run.total_variable_cost,
            "total_fixed_cost": run.total_fixed_cost,
            "total_profit": run.total_profit,
            "avg_daily_profit": run.avg_daily_profit,
            "final_inventory": run.final_inventory,
            "avg_inventory": run.avg_inventory,
            "capacity_shortage_days": run.capacity_shortage_days,
            "inventory_shortage_days": run.inventory_shortage_days,
            "service_level": run.service_level,
            "final_cash": run.final_cash,
            "model_version": run.model_version,
            "execution_time_seconds": run.execution_time_seconds,
            "created_at": run.created_at.isoformat()
        })

        if request.include_daily:
            results = db.query(SimulationResult).filter(SimulationResult.run_id == run.id).order_by(SimulationResult.date).all()
            for r in results:
                daily_data.append({
                    "run_id": r.run_id,
                    "date": r.date.isoformat(),
                    "day_index": r.day_index,
                    "demand_observed": r.demand_observed,
                    "scenario_demand": r.scenario_demand,
                    "production": r.production,
                    "sales": r.sales,
                    "selling_price": r.selling_price,
                    "revenue": r.revenue,
                    "material_inventory_opening": r.material_inventory_opening,
                    "material_purchases": r.material_purchases,
                    "material_usage": r.material_usage,
                    "material_inventory_closing": r.material_inventory_closing,
                    "variable_material_cost": r.variable_material_cost,
                    "fixed_operating_cost": r.fixed_operating_cost,
                    "total_operating_cost": r.total_operating_cost,
                    "operating_profit": r.operating_profit,
                    "cash_opening": r.cash_opening,
                    "purchase_cash_outflow": r.purchase_cash_outflow,
                    "sales_cash_inflow": r.sales_cash_inflow,
                    "fixed_cost_cash_outflow": r.fixed_cost_cash_outflow,
                    "cash_closing": r.cash_closing,
                    "capacity_limited": r.capacity_limited,
                    "inventory_limited": r.inventory_limited,
                    "unmet_demand": r.unmet_demand
                })

    if request.format == "json":
        output = {
            "summary": summary_data,
            "daily_results": daily_data if request.include_daily else []
        }
        json_str = json.dumps(output, indent=2)
        return StreamingResponse(
            io.BytesIO(json_str.encode()),
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=simulation_export.json"}
        )

    elif request.format == "csv":
        # Create CSV with summary
        summary_df = pd.DataFrame(summary_data)
        output = io.StringIO()
        summary_df.to_csv(output, index=False)

        if request.include_daily and daily_data:
            output.write("\n\n--- DAILY RESULTS ---\n")
            daily_df = pd.DataFrame(daily_data)
            daily_df.to_csv(output, index=False)

        csv_str = output.getvalue()
        return StreamingResponse(
            io.BytesIO(csv_str.encode()),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=simulation_export.csv"}
        )

    elif request.format == "excel":
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)

            if request.include_daily and daily_data:
                daily_df = pd.DataFrame(daily_data)
                daily_df.to_excel(writer, sheet_name='Daily Results', index=False)

        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=simulation_export.xlsx"}
        )

    else:
        raise HTTPException(status_code=400, detail="Unsupported format")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
"""
Pydantic models for API request/response validation.
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime


class SimulationParametersModel(BaseModel):
    """Simulation parameters input model."""
    model_config = ConfigDict(allow_inf_nan=False)
    material_per_unit: float = Field(default=1.0, gt=0, description="Material units per coffee unit")
    material_unit_cost: float = Field(default=0.80, ge=0, description="Cost per material unit (USD)")
    initial_inventory: float = Field(default=5000.0, ge=0, description="Initial inventory (material units)")
    safety_stock: float = Field(default=500.0, ge=0, description="Safety stock level (material units)")
    target_inventory: float = Field(default=3000.0, ge=0, description="Target inventory level (material units)")
    lead_time: int = Field(default=3, ge=0, description="Lead time in days")
    production_capacity: float = Field(default=1000.0, ge=0, description="Daily production capacity (coffee units)")
    fixed_operating_cost: float = Field(default=200.0, ge=0, description="Fixed daily operating cost (USD)")
    initial_cash: float = Field(default=0.0, description="Initial cash balance (USD)")
    demand_factor: float = Field(default=1.00, ge=0, description="Demand multiplier")
    material_cost_factor: float = Field(default=1.00, ge=0, description="Material cost multiplier")


class ScenarioConfigModel(BaseModel):
    """Scenario configuration model."""
    scenario_id: str = Field(..., description="Unique scenario identifier")
    name: str = Field(..., description="Scenario display name")
    demand_factor: float = Field(default=1.00, ge=0, description="Demand multiplier")
    material_cost_factor: float = Field(default=1.00, ge=0, description="Material cost multiplier")
    description: str = Field(default="", description="Scenario description")


class SimulationRequest(BaseModel):
    """Request model for single simulation run."""
    daily_data: List[Dict[str, Any]] = Field(..., description="Daily aggregated data")
    parameters: Optional[SimulationParametersModel] = Field(default=None, description="Simulation parameters")
    scenario: Optional[ScenarioConfigModel] = Field(default=None, description="Scenario configuration")
    start_date: Optional[str] = Field(default=None, description="Start date filter (YYYY-MM-DD)")
    end_date: Optional[str] = Field(default=None, description="End date filter (YYYY-MM-DD)")


class CompareScenariosRequest(BaseModel):
    """Request model for scenario comparison."""
    daily_data: List[Dict[str, Any]] = Field(..., description="Daily aggregated data")
    parameters: Optional[SimulationParametersModel] = Field(default=None, description="Base simulation parameters")
    scenario_ids: Optional[List[str]] = Field(default=None, description="List of scenario IDs to compare (default: all)")
    start_date: Optional[str] = Field(default=None, description="Start date filter (YYYY-MM-DD)")
    end_date: Optional[str] = Field(default=None, description="End date filter (YYYY-MM-DD)")


class SensitivityRequest(BaseModel):
    """Request model for sensitivity analysis."""
    daily_data: List[Dict[str, Any]] = Field(..., description="Daily aggregated data")
    parameters: Optional[SimulationParametersModel] = Field(default=None, description="Base simulation parameters")
    scenario: Optional[ScenarioConfigModel] = Field(default=None, description="Base scenario")
    parameter_name: str = Field(..., description="Parameter to vary")
    parameter_values: List[float] = Field(..., description="List of values to test")
    start_date: Optional[str] = Field(default=None, description="Start date filter (YYYY-MM-DD)")
    end_date: Optional[str] = Field(default=None, description="End date filter (YYYY-MM-DD)")


class DailyResultModel(BaseModel):
    """Single day simulation result."""
    date: str
    demand_observed: float
    scenario_demand: float
    production: float
    sales: float
    selling_price: float
    revenue: float
    material_inventory_opening: float
    material_purchases: float
    material_usage: float
    material_inventory_closing: float
    variable_material_cost: float
    fixed_operating_cost: float
    total_operating_cost: float
    operating_profit: float
    cash_opening: float
    purchase_cash_outflow: float
    sales_cash_inflow: float
    fixed_cost_cash_outflow: float
    cash_closing: float
    capacity_limited: bool
    inventory_limited: bool
    unmet_demand: float


class SimulationMetadataModel(BaseModel):
    """Simulation metadata."""
    experiment_id: str
    scenario_id: str
    scenario_name: str
    start_date: str
    end_date: str
    execution_time: str
    model_version: str
    parameters: Dict[str, Any]
    num_days: int


class SimulationResponse(BaseModel):
    """Response model for single simulation run."""
    results: List[DailyResultModel]
    metadata: SimulationMetadataModel
    summary: Dict[str, Any]


class ComparisonResponse(BaseModel):
    """Response model for scenario comparison."""
    comparison: List[Dict[str, Any]]
    detailed_comparison: List[Dict[str, Any]]


class SensitivityResponse(BaseModel):
    """Response model for sensitivity analysis."""
    results: List[Dict[str, Any]]


class ValidationResponse(BaseModel):
    """Response model for validation tests."""
    all_passed: bool
    total_tests: int
    passed_tests: int
    equation_tests: Dict[str, Dict[str, bool]]
    boundary_tests: Dict[str, Dict[str, bool]]
    behavioral_tests: Dict[str, bool]


class ScenarioListResponse(BaseModel):
    """Response model for listing scenarios."""
    scenarios: List[ScenarioConfigModel]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: str


class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str
    error_code: Optional[str] = None
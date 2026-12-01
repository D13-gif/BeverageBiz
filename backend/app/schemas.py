"""
Database models and Pydantic schemas for BeverageBiz Analytics.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, Date
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid

from app.database import Base


class Dataset(Base):
    """Dataset metadata table."""
    __tablename__ = "datasets"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=True)
    total_rows = Column(Integer, nullable=True)
    total_columns = Column(Integer, nullable=True)
    date_range_start = Column(Date, nullable=True)
    date_range_end = Column(Date, nullable=True)
    coffee_rows = Column(Integer, nullable=True)
    daily_rows = Column(Integer, nullable=True)
    status = Column(String(50), default="uploaded")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    simulation_runs = relationship("SimulationRun", back_populates="dataset")


class BusinessParameters(Base):
    """Business parameters table."""
    __tablename__ = "business_parameters"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # Material parameters
    material_per_unit = Column(Float, nullable=False, default=1.0)
    material_unit_cost = Column(Float, nullable=False, default=0.80)
    initial_inventory = Column(Float, nullable=False, default=5000.0)
    safety_stock = Column(Float, nullable=False, default=500.0)
    target_inventory = Column(Float, nullable=False, default=3000.0)
    lead_time = Column(Integer, nullable=False, default=3)
    
    # Production parameters
    production_capacity = Column(Float, nullable=False, default=1000.0)
    
    # Cost parameters
    fixed_operating_cost = Column(Float, nullable=False, default=200.0)
    
    # Cash parameters
    initial_cash = Column(Float, nullable=False, default=0.0)
    
    # Scenario factors
    demand_factor = Column(Float, nullable=False, default=1.00)
    material_cost_factor = Column(Float, nullable=False, default=1.00)
    
    # Metadata
    is_default = Column(Boolean, default=False)
    source = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    simulation_runs = relationship("SimulationRun", back_populates="parameters")


class Scenario(Base):
    """Scenario configuration table."""
    __tablename__ = "scenarios"

    id = Column(String(50), primary_key=True)
    name = Column(String(255), nullable=False)
    demand_factor = Column(Float, nullable=False, default=1.00)
    material_cost_factor = Column(Float, nullable=False, default=1.00)
    description = Column(Text, nullable=True)
    is_predefined = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class SimulationRun(Base):
    """Simulation run metadata table."""
    __tablename__ = "simulation_runs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    experiment_id = Column(String(36), nullable=False, index=True)
    scenario_id = Column(String(50), ForeignKey("scenarios.id"), nullable=False)
    dataset_id = Column(String(36), ForeignKey("datasets.id"), nullable=False)
    parameters_id = Column(String(36), ForeignKey("business_parameters.id"), nullable=True)
    
    # Date range
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    num_days = Column(Integer, nullable=True)
    
    # Summary metrics
    total_demand = Column(Float, nullable=True)
    total_production = Column(Float, nullable=True)
    total_sales = Column(Float, nullable=True)
    total_revenue = Column(Float, nullable=True)
    total_variable_cost = Column(Float, nullable=True)
    total_fixed_cost = Column(Float, nullable=True)
    total_profit = Column(Float, nullable=True)
    avg_daily_profit = Column(Float, nullable=True)
    final_inventory = Column(Float, nullable=True)
    avg_inventory = Column(Float, nullable=True)
    capacity_shortage_days = Column(Integer, nullable=True)
    inventory_shortage_days = Column(Integer, nullable=True)
    service_level = Column(Float, nullable=True)
    final_cash = Column(Float, nullable=True)
    
    # Metadata
    model_version = Column(String(50), default="1.0.0")
    parameters_snapshot = Column(Text, nullable=True)
    scenario_snapshot = Column(Text, nullable=True)
    execution_time_seconds = Column(Float, nullable=True)
    status = Column(String(50), default="completed")
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    dataset = relationship("Dataset", back_populates="simulation_runs")
    parameters = relationship("BusinessParameters", back_populates="simulation_runs")
    scenario = relationship("Scenario")
    daily_results = relationship("SimulationResult", back_populates="run", cascade="all, delete-orphan")


class SimulationResult(Base):
    """Daily simulation results table."""
    __tablename__ = "simulation_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(String(36), ForeignKey("simulation_runs.id"), nullable=False, index=True)
    
    # Date
    date = Column(Date, nullable=False)
    day_index = Column(Integer, nullable=True)
    
    # Demand
    demand_observed = Column(Float, nullable=True)
    scenario_demand = Column(Float, nullable=True)
    
    # Production & Sales
    production = Column(Float, nullable=True)
    sales = Column(Float, nullable=True)
    selling_price = Column(Float, nullable=True)
    
    # Revenue
    revenue = Column(Float, nullable=True)
    
    # Inventory
    material_inventory_opening = Column(Float, nullable=True)
    material_purchases = Column(Float, nullable=True)
    material_usage = Column(Float, nullable=True)
    material_inventory_closing = Column(Float, nullable=True)
    
    # Costs
    variable_material_cost = Column(Float, nullable=True)
    fixed_operating_cost = Column(Float, nullable=True)
    total_operating_cost = Column(Float, nullable=True)
    
    # Profit
    operating_profit = Column(Float, nullable=True)
    
    # Cash
    cash_opening = Column(Float, nullable=True)
    purchase_cash_outflow = Column(Float, nullable=True)
    sales_cash_inflow = Column(Float, nullable=True)
    fixed_cost_cash_outflow = Column(Float, nullable=True)
    cash_closing = Column(Float, nullable=True)
    
    # Flags
    capacity_limited = Column(Boolean, default=False)
    inventory_limited = Column(Boolean, default=False)
    unmet_demand = Column(Float, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    run = relationship("SimulationRun", back_populates="daily_results")


class ResearchReference(Base):
    """Research references table."""
    __tablename__ = "research_references"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(500), nullable=False)
    authors = Column(String(500), nullable=True)
    year = Column(Integer, nullable=True)
    journal = Column(String(500), nullable=True)
    doi = Column(String(200), nullable=True)
    url = Column(String(500), nullable=True)
    supported_variables = Column(Text, nullable=True)
    relevance_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# Pydantic Schemas for API
class DatasetCreate(BaseModel):
    name: str
    filename: str
    total_rows: Optional[int] = None
    total_columns: Optional[int] = None
    date_range_start: Optional[str] = None
    date_range_end: Optional[str] = None
    coffee_rows: Optional[int] = None
    daily_rows: Optional[int] = None


class DatasetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    filename: str
    total_rows: Optional[int]
    total_columns: Optional[int]
    date_range_start: Optional[str]
    date_range_end: Optional[str]
    coffee_rows: Optional[int]
    daily_rows: Optional[int]
    status: str
    created_at: str

class ParametersCreate(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    name: str
    description: Optional[str] = None
    material_per_unit: float = Field(default=1.0, gt=0)
    material_unit_cost: float = Field(default=0.80, ge=0)
    initial_inventory: float = Field(default=5000.0, ge=0)
    safety_stock: float = Field(default=500.0, ge=0)
    target_inventory: float = Field(default=3000.0, ge=0)
    lead_time: int = Field(default=3, ge=0)
    production_capacity: float = Field(default=1000.0, ge=0)
    fixed_operating_cost: float = Field(default=200.0, ge=0)
    initial_cash: float = Field(default=0.0)
    demand_factor: float = Field(default=1.00, ge=0)
    material_cost_factor: float = Field(default=1.00, ge=0)
    source: Optional[str] = None
    is_default: bool = False


class ParametersUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    material_per_unit: Optional[float] = Field(default=None, gt=0)
    material_unit_cost: Optional[float] = Field(default=None, ge=0)
    initial_inventory: Optional[float] = Field(default=None, ge=0)
    safety_stock: Optional[float] = Field(default=None, ge=0)
    target_inventory: Optional[float] = Field(default=None, ge=0)
    lead_time: Optional[int] = Field(default=None, ge=0)
    production_capacity: Optional[float] = Field(default=None, ge=0)
    fixed_operating_cost: Optional[float] = Field(default=None, ge=0)
    initial_cash: Optional[float] = None
    demand_factor: Optional[float] = Field(default=None, ge=0)
    material_cost_factor: Optional[float] = Field(default=None, ge=0)
    source: Optional[str] = None


class ParametersResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    description: Optional[str]
    material_per_unit: float
    material_unit_cost: float
    initial_inventory: float
    safety_stock: float
    target_inventory: float
    lead_time: int
    production_capacity: float
    fixed_operating_cost: float
    initial_cash: float
    demand_factor: float
    material_cost_factor: float
    is_default: bool
    source: Optional[str]
    created_at: str
    updated_at: str

class ScenarioCreate(BaseModel):
    id: str
    name: str
    demand_factor: float = Field(default=1.00, ge=0)
    material_cost_factor: float = Field(default=1.00, ge=0)
    description: Optional[str] = None


class ScenarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    demand_factor: float
    material_cost_factor: float
    description: Optional[str]
    is_predefined: bool
    created_at: str

class SimulationRunCreate(BaseModel):
    experiment_id: str
    scenario_id: str
    dataset_id: str
    parameters_id: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class SimulationRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    experiment_id: str
    scenario_id: str
    dataset_id: str
    parameters_id: Optional[str]
    start_date: Optional[str]
    end_date: Optional[str]
    num_days: Optional[int]
    total_demand: Optional[float]
    total_production: Optional[float]
    total_sales: Optional[float]
    total_revenue: Optional[float]
    total_variable_cost: Optional[float]
    total_fixed_cost: Optional[float]
    total_profit: Optional[float]
    avg_daily_profit: Optional[float]
    final_inventory: Optional[float]
    avg_inventory: Optional[float]
    capacity_shortage_days: Optional[int]
    inventory_shortage_days: Optional[int]
    service_level: Optional[float]
    final_cash: Optional[float]
    model_version: str
    execution_time_seconds: Optional[float]
    status: str
    created_at: str
    parameters_snapshot: Optional[Dict[str, Any]] = None
    scenario_snapshot: Optional[Dict[str, Any]] = None

class SimulationResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    run_id: str
    date: str
    day_index: Optional[int]
    demand_observed: Optional[float]
    scenario_demand: Optional[float]
    production: Optional[float]
    sales: Optional[float]
    selling_price: Optional[float]
    revenue: Optional[float]
    material_inventory_opening: Optional[float]
    material_purchases: Optional[float]
    material_usage: Optional[float]
    material_inventory_closing: Optional[float]
    variable_material_cost: Optional[float]
    fixed_operating_cost: Optional[float]
    total_operating_cost: Optional[float]
    operating_profit: Optional[float]
    cash_opening: Optional[float]
    purchase_cash_outflow: Optional[float]
    sales_cash_inflow: Optional[float]
    fixed_cost_cash_outflow: Optional[float]
    cash_closing: Optional[float]
    capacity_limited: bool
    inventory_limited: bool
    unmet_demand: Optional[float]

class ReferenceCreate(BaseModel):
    title: str
    authors: Optional[str] = None
    year: Optional[int] = None
    journal: Optional[str] = None
    doi: Optional[str] = None
    url: Optional[str] = None
    supported_variables: Optional[str] = None
    relevance_notes: Optional[str] = None


class ReferenceUpdate(BaseModel):
    title: Optional[str] = None
    authors: Optional[str] = None
    year: Optional[int] = None
    journal: Optional[str] = None
    doi: Optional[str] = None
    url: Optional[str] = None
    supported_variables: Optional[str] = None
    relevance_notes: Optional[str] = None


class ReferenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    authors: Optional[str]
    year: Optional[int]
    journal: Optional[str]
    doi: Optional[str]
    url: Optional[str]
    supported_variables: Optional[str]
    relevance_notes: Optional[str]
    created_at: str



class DashboardSummary(BaseModel):
    total_coffee_sold: float
    total_revenue: float
    avg_daily_sales: float
    avg_selling_price: float
    date_range_start: str
    date_range_end: str
    total_days: int
    top_products: List[Dict[str, Any]]
    daily_sales_trend: List[Dict[str, Any]]
    daily_revenue_trend: List[Dict[str, Any]]
    sales_by_day_of_week: Dict[str, float]
    sales_by_hour: Dict[int, float]


class ExportRequest(BaseModel):
    run_ids: List[str]
    format: str = Field(default="csv", pattern="^(csv|json|excel)$")
    include_daily: bool = True
    include_summary: bool = True
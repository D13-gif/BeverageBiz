"""
Simulation Configuration Module

Centralized configuration for the BeverageBiz dynamic system simulation.
All parameters are defined with their default values, units, and source status.
"""

from dataclasses import dataclass, field
from typing import Dict, Optional
from datetime import date
import math


@dataclass
class SimulationParameters:
    """Core simulation parameters with validation and documentation."""
    
    # Material parameters
    material_per_unit: float = 1.0          # unit bahan / unit kopi
    material_unit_cost: float = 0.80        # USD / unit bahan
    
    # Inventory parameters
    initial_inventory: float = 5000.0       # unit bahan
    safety_stock: float = 500.0             # unit bahan
    target_inventory: float = 3000.0        # unit bahan
    lead_time: int = 3                      # hari
    
    # Production parameters
    production_capacity: float = 1000.0     # unit kopi / hari
    
    # Cost parameters
    fixed_operating_cost: float = 200.0     # USD / hari
    
    # Cash parameters
    initial_cash: float = 0.0               # USD
    
    # Scenario factors
    demand_factor: float = 1.00             # rasio (tanpa satuan)
    material_cost_factor: float = 1.00      # rasio (tanpa satuan)
    
    def validate(self) -> None:
        """Validate all parameters are within acceptable ranges."""
        errors = []

        numeric_fields = [
            "material_per_unit", "material_unit_cost", "initial_inventory",
            "safety_stock", "target_inventory", "lead_time",
            "production_capacity", "fixed_operating_cost", "initial_cash",
            "demand_factor", "material_cost_factor",
        ]
        for field_name in numeric_fields:
            value = getattr(self, field_name)
            if not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                errors.append(f"{field_name} must be finite")
        
        if self.material_per_unit <= 0:
            errors.append("material_per_unit must be > 0")
        if self.material_unit_cost < 0:
            errors.append("material_unit_cost must be >= 0")
        if self.initial_inventory < 0:
            errors.append("initial_inventory must be >= 0")
        if self.safety_stock < 0:
            errors.append("safety_stock must be >= 0")
        if self.target_inventory < 0:
            errors.append("target_inventory must be >= 0")
        if self.lead_time < 0:
            errors.append("lead_time must be >= 0")
        if self.production_capacity < 0:
            errors.append("production_capacity must be >= 0")
        if self.fixed_operating_cost < 0:
            errors.append("fixed_operating_cost must be >= 0")
        if self.initial_cash < -1e9:  # allow negative but not extreme
            errors.append("initial_cash too negative")
        if self.demand_factor < 0:
            errors.append("demand_factor must be >= 0")
        if self.material_cost_factor < 0:
            errors.append("material_cost_factor must be >= 0")
            
        if errors:
            raise ValueError("; ".join(errors))
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            "material_per_unit": self.material_per_unit,
            "material_unit_cost": self.material_unit_cost,
            "initial_inventory": self.initial_inventory,
            "safety_stock": self.safety_stock,
            "target_inventory": self.target_inventory,
            "lead_time": self.lead_time,
            "production_capacity": self.production_capacity,
            "fixed_operating_cost": self.fixed_operating_cost,
            "initial_cash": self.initial_cash,
            "demand_factor": self.demand_factor,
            "material_cost_factor": self.material_cost_factor,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "SimulationParameters":
        """Create from dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class ScenarioConfig:
    """Scenario configuration with metadata."""
    scenario_id: str
    name: str
    demand_factor: float
    material_cost_factor: float
    description: str = ""
    
    def to_dict(self) -> Dict:
        return {
            "scenario_id": self.scenario_id,
            "name": self.name,
            "demand_factor": self.demand_factor,
            "material_cost_factor": self.material_cost_factor,
            "description": self.description,
        }


# Predefined scenarios per research specification
DEFAULT_SCENARIOS = {
    "S1": ScenarioConfig(
        scenario_id="S1",
        name="Baseline",
        demand_factor=1.00,
        material_cost_factor=1.00,
        description="Kondisi acuan"
    ),
    "S2": ScenarioConfig(
        scenario_id="S2",
        name="Demand Growth",
        demand_factor=1.10,
        material_cost_factor=1.00,
        description="Dampak permintaan naik 10%"
    ),
    "S3": ScenarioConfig(
        scenario_id="S3",
        name="Demand Decline",
        demand_factor=0.90,
        material_cost_factor=1.00,
        description="Dampak permintaan turun 10%"
    ),
    "S4": ScenarioConfig(
        scenario_id="S4",
        name="Cost Increase",
        demand_factor=1.00,
        material_cost_factor=1.15,
        description="Dampak biaya bahan naik 15%"
    ),
    "S5": ScenarioConfig(
        scenario_id="S5",
        name="Combined Stress",
        demand_factor=1.10,
        material_cost_factor=1.15,
        description="Permintaan dan biaya meningkat"
    ),
    "S6": ScenarioConfig(
        scenario_id="S6",
        name="Efficiency",
        demand_factor=1.10,
        material_cost_factor=0.95,
        description="Permintaan naik, biaya bahan turun 5%"
    ),
}


@dataclass
class SimulationMetadata:
    """Metadata for simulation runs."""
    experiment_id: str
    scenario_id: str
    scenario_name: str
    start_date: date
    end_date: date
    execution_time: str
    model_version: str = "1.0"
    parameters: Dict = field(default_factory=dict)
    num_days: int = 0
    
    def to_dict(self) -> Dict:
        return {
            "experiment_id": self.experiment_id,
            "scenario_id": self.scenario_id,
            "scenario_name": self.scenario_name,
            "start_date": self.start_date.isoformat() if isinstance(self.start_date, date) else str(self.start_date),
            "end_date": self.end_date.isoformat() if isinstance(self.end_date, date) else str(self.end_date),
            "execution_time": self.execution_time,
            "model_version": self.model_version,
            "parameters": self.parameters,
            "num_days": self.num_days,
        }
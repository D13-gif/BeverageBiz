"""
Production Module

Functions for production calculation based on demand, capacity, and material constraints.
"""

import numpy as np
from typing import Tuple
from .inventory import calculate_available_production_by_material


def calculate_production(
    demand: float,
    capacity: float,
    inventory: float,
    material_per_unit: float
) -> Tuple[float, bool, bool]:
    """
    Calculate actual production quantity.
    
    Production is limited by:
    1. Demand (cannot produce more than demanded)
    2. Capacity (machine/labor limit)
    3. Material availability (inventory / material_per_unit)
    
    Args:
        demand: Scenario demand for the day (unit kopi)
        capacity: Daily production capacity (unit kopi/hari)
        inventory: Opening material inventory (unit bahan)
        material_per_unit: Material required per unit product (unit bahan/unit kopi)
    
    Returns:
        Tuple of (production_quantity, capacity_limited, inventory_limited)
    """
    if demand < 0:
        demand = 0.0
    if capacity < 0:
        capacity = 0.0
    if inventory < 0:
        inventory = 0.0
    if material_per_unit <= 0:
        raise ValueError("material_per_unit must be > 0")
    
    # Calculate material-constrained production
    max_by_material = calculate_available_production_by_material(inventory, material_per_unit)
    
    # Production is minimum of all constraints
    production = min(demand, capacity, max_by_material)
    production = max(0.0, production)
    
    # Flags for analysis
    capacity_limited = production >= capacity and capacity > 0
    inventory_limited = production >= max_by_material and max_by_material > 0
    
    return production, capacity_limited, inventory_limited


def calculate_sales(demand: float, production: float) -> float:
    """
    Calculate actual sales.
    
    Sales = min(Demand, Production)
    
    Assumption: All production is available for sale on the same day.
    No finished goods inventory in base model.
    
    Args:
        demand: Scenario demand (unit kopi)
        production: Actual production (unit kopi)
    
    Returns:
        Sales quantity (unit kopi)
    """
    return min(demand, production)


def calculate_material_usage(production: float, material_per_unit: float) -> float:
    """
    Calculate material usage for production.
    
    Usage = Production * material_per_unit
    
    Args:
        production: Actual production quantity (unit kopi)
        material_per_unit: Material per unit product (unit bahan/unit kopi)
    
    Returns:
        Material usage (unit bahan)
    """
    if material_per_unit <= 0:
        raise ValueError("material_per_unit must be > 0")
    return production * material_per_unit
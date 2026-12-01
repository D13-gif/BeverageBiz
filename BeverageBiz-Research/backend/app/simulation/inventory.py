"""
Inventory Module

Functions for inventory management: reorder point calculation, 
purchase quantity calculation, and inventory updates.
"""

import pandas as pd
import numpy as np
from typing import Tuple, Optional


def calculate_reorder_point(
    average_daily_usage: float,
    lead_time: int,
    safety_stock: float
) -> float:
    """
    Calculate Reorder Point (ROP).
    
    ROP = AverageDailyUsage * LeadTime + SafetyStock
    
    Args:
        average_daily_usage: Average daily material usage (unit bahan/hari)
        lead_time: Supplier lead time (hari)
        safety_stock: Safety stock level (unit bahan)
    
    Returns:
        Reorder point (unit bahan)
    """
    if average_daily_usage < 0:
        raise ValueError("average_daily_usage must be >= 0")
    if lead_time < 0:
        raise ValueError("lead_time must be >= 0")
    if safety_stock < 0:
        raise ValueError("safety_stock must be >= 0")
    
    return average_daily_usage * lead_time + safety_stock


def calculate_purchase_quantity(
    current_inventory: float,
    reorder_point: float,
    target_inventory: float
) -> float:
    """
    Calculate purchase quantity based on reorder point policy.
    
    If inventory <= ROP: purchase up to target inventory
    Else: no purchase
    
    Args:
        current_inventory: Current inventory level (unit bahan)
        reorder_point: Reorder point threshold (unit bahan)
        target_inventory: Target inventory level (unit bahan)
    
    Returns:
        Purchase quantity (unit bahan)
    """
    if current_inventory <= reorder_point:
        return max(0.0, target_inventory - current_inventory)
    return 0.0


def calculate_available_production_by_material(
    inventory: float,
    material_per_unit: float
) -> float:
    """
    Calculate maximum production possible given current material inventory.
    
    AvailableProduction = Inventory / material_per_unit
    
    Args:
        inventory: Current material inventory (unit bahan)
        material_per_unit: Material required per unit product (unit bahan/unit kopi)
    
    Returns:
        Maximum producible units (unit kopi)
    """
    if material_per_unit <= 0:
        raise ValueError("material_per_unit must be > 0")
    if inventory < 0:
        inventory = 0.0
    
    return inventory / material_per_unit


def update_inventory(
    opening_inventory: float,
    purchases: float,
    usage: float
) -> float:
    """
    Update inventory: closing = opening + purchases - usage.
    
    Args:
        opening_inventory: Inventory at start of period (unit bahan)
        purchases: Material purchases during period (unit bahan)
        usage: Material usage during period (unit bahan)
    
    Returns:
        Closing inventory (unit bahan)
    """
    closing = opening_inventory + purchases - usage
    return max(0.0, closing)  # Ensure non-negative


def calculate_average_daily_usage(
    usage_series: pd.Series,
    window: Optional[int] = None
) -> float:
    """
    Calculate average daily material usage.
    
    Args:
        usage_series: Series of daily material usage
        window: Optional rolling window size (None = all history)
    
    Returns:
        Average daily usage (unit bahan/hari)
    """
    if window is not None and window > 0:
        # Use rolling average of last 'window' days
        recent = usage_series.tail(window)
        return float(recent.mean())
    return float(usage_series.mean())


def validate_inventory_nonnegative(inventory: float, context: str = "inventory") -> None:
    """Validate inventory is not negative."""
    if inventory < 0:
        raise ValueError(f"{context} cannot be negative: {inventory}")
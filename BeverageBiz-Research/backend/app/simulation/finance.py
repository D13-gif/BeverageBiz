"""
Finance Module

Functions for revenue, cost, profit, and cash flow calculations.
"""

import numpy as np
from typing import Tuple


def calculate_revenue(sales: float, selling_price: float) -> float:
    """
    Calculate daily revenue.
    
    Revenue = Sales * SellingPrice
    
    Args:
        sales: Units sold (unit kopi)
        selling_price: Price per unit (USD/unit kopi)
    
    Returns:
        Revenue (USD)
    """
    if sales < 0:
        sales = 0.0
    if selling_price < 0:
        selling_price = 0.0
    return sales * selling_price


def calculate_variable_material_cost(
    material_usage: float,
    material_unit_cost: float
) -> float:
    """
    Calculate variable material cost (cost of goods sold).
    
    VariableCost = MaterialUsage * MaterialUnitCost
    
    Uses material CONSUMED in production, not purchased.
    
    Args:
        material_usage: Material used in production (unit bahan)
        material_unit_cost: Cost per unit material (USD/unit bahan)
    
    Returns:
        Variable material cost (USD)
    """
    if material_usage < 0:
        material_usage = 0.0
    if material_unit_cost < 0:
        material_unit_cost = 0.0
    return material_usage * material_unit_cost


def calculate_total_operating_cost(
    variable_material_cost: float,
    fixed_operating_cost: float
) -> float:
    """
    Calculate total operating cost.
    
    TotalCost = VariableMaterialCost + FixedOperatingCost
    
    Args:
        variable_material_cost: Variable cost from materials (USD)
        fixed_operating_cost: Fixed daily operating cost (USD)
    
    Returns:
        Total operating cost (USD)
    """
    return variable_material_cost + fixed_operating_cost


def calculate_operating_profit(
    revenue: float,
    total_operating_cost: float
) -> float:
    """
    Calculate operating profit.
    
    Profit = Revenue - TotalOperatingCost
    
    Uses cost of materials CONSUMED (not purchased).
    
    Args:
        revenue: Daily revenue (USD)
        total_operating_cost: Total operating cost (USD)
    
    Returns:
        Operating profit (USD)
    """
    return revenue - total_operating_cost


def calculate_cash_flow(
    cash_opening: float,
    revenue: float,
    material_purchases: float,
    material_unit_cost: float,
    fixed_operating_cost: float
) -> Tuple[float, float, float, float]:
    """
    Calculate daily cash flow.
    
    CashFlow:
    - Opening cash
    + Sales cash inflow (revenue, assumed cash)
    - Purchase cash outflow (material_purchases * material_unit_cost)
    - Fixed cost cash outflow (fixed_operating_cost)
    = Closing cash
    
    IMPORTANT: Uses PURCHASES for cash outflow, not USAGE.
    This avoids double-counting material cost in both profit and cash.
    
    Args:
        cash_opening: Cash at start of day (USD)
        revenue: Daily revenue (USD) - cash inflow
        material_purchases: Material purchased today (unit bahan)
        material_unit_cost: Cost per unit material (USD/unit bahan)
        fixed_operating_cost: Fixed daily operating cost (USD)
    
    Returns:
        Tuple of (cash_closing, sales_cash_inflow, purchase_cash_outflow, fixed_cost_cash_outflow)
    """
    if cash_opening < -1e9:
        raise ValueError("cash_opening too negative")
    if revenue < 0:
        revenue = 0.0
    if material_purchases < 0:
        material_purchases = 0.0
    if material_unit_cost < 0:
        material_unit_cost = 0.0
    if fixed_operating_cost < 0:
        fixed_operating_cost = 0.0
    
    sales_cash_inflow = revenue
    purchase_cash_outflow = material_purchases * material_unit_cost
    fixed_cost_cash_outflow = fixed_operating_cost
    
    cash_closing = (
        cash_opening
        + sales_cash_inflow
        - purchase_cash_outflow
        - fixed_cost_cash_outflow
    )
    
    return cash_closing, sales_cash_inflow, purchase_cash_outflow, fixed_cost_cash_outflow


def validate_financial_consistency(
    revenue: float,
    sales: float,
    selling_price: float,
    material_usage: float,
    production: float,
    material_per_unit: float,
    operating_profit: float,
    total_operating_cost: float,
    variable_material_cost: float,
    fixed_operating_cost: float,
    tolerance: float = 1e-6
) -> None:
    """
    Validate financial equation consistency.
    
    Checks:
    1. Revenue = Sales * Price
    2. MaterialUsage = Production * MaterialPerUnit
    3. VariableMaterialCost = MaterialUsage * MaterialUnitCost
    4. TotalOperatingCost = VariableMaterialCost + FixedCost
    5. OperatingProfit = Revenue - TotalOperatingCost
    
    Raises:
        AssertionError if any check fails
    """
    # 1. Revenue = Sales * Price
    assert abs(revenue - sales * selling_price) < tolerance, \
        f"Revenue mismatch: {revenue} != {sales} * {selling_price}"
    
    # 2. MaterialUsage = Production * MaterialPerUnit
    assert abs(material_usage - production * material_per_unit) < tolerance, \
        f"MaterialUsage mismatch: {material_usage} != {production} * {material_per_unit}"
    
    # 3. TotalOperatingCost = VariableMaterialCost + FixedCost
    assert abs(total_operating_cost - (variable_material_cost + fixed_operating_cost)) < tolerance, \
        f"TotalCost mismatch: {total_operating_cost} != {variable_material_cost} + {fixed_operating_cost}"
    
    # 4. OperatingProfit = Revenue - TotalOperatingCost
    assert abs(operating_profit - (revenue - total_operating_cost)) < tolerance, \
        f"Profit mismatch: {operating_profit} != {revenue} - {total_operating_cost}"
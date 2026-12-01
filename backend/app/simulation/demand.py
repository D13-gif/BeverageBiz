"""
Demand Module

Functions for preparing demand series from historical data and applying scenario factors.
"""

import pandas as pd
import numpy as np
from typing import Tuple, Optional
from .config import SimulationParameters, ScenarioConfig


def prepare_demand_series(
    daily_data: pd.DataFrame,
    scenario: ScenarioConfig,
    demand_col: str = "demand_observed",
    date_col: str = "date"
) -> pd.DataFrame:
    """
    Prepare scenario demand series from historical observed demand.
    
    Args:
        daily_data: DataFrame with daily aggregated data (must have date_col and demand_col)
        scenario: ScenarioConfig with demand_factor
        demand_col: Column name for observed demand
        date_col: Column name for date
    
    Returns:
        DataFrame with columns: date, demand_observed, scenario_demand
    """
    # Validate required columns
    if date_col not in daily_data.columns:
        raise ValueError(f"Required column '{date_col}' not found in data")
    if demand_col not in daily_data.columns:
        raise ValueError(f"Required column '{demand_col}' not found in data")
    
    # Ensure sorted by date
    df = daily_data.sort_values(date_col).reset_index(drop=True).copy()
    
    # Apply scenario factor
    df["scenario_demand"] = df[demand_col] * scenario.demand_factor
    
    # Ensure non-negative
    df["scenario_demand"] = df["scenario_demand"].clip(lower=0)
    
    return df[[date_col, demand_col, "scenario_demand"]]


def get_selling_price_series(
    daily_data: pd.DataFrame,
    price_col: str = "average_price",
    date_col: str = "date"
) -> pd.Series:
    """
    Get daily selling price series from observed data.
    
    Uses the weighted average price: revenue / demand for each day.
    
    Args:
        daily_data: DataFrame with daily aggregated data
        price_col: Column name for average price
        date_col: Column name for date
    
    Returns:
        Series indexed by date with selling prices
    """
    df = daily_data.sort_values(date_col).reset_index(drop=True).copy()
    
    if price_col in df.columns:
        prices = df[price_col].copy()
    else:
        # Calculate from revenue and demand
        if "revenue_observed" in df.columns and "demand_observed" in df.columns:
            prices = df["revenue_observed"] / df["demand_observed"].replace(0, np.nan)
        else:
            raise ValueError("Cannot determine selling price: missing required columns")
    
    # Forward fill any NaN prices
    prices = prices.ffill().fillna(0)
    
    return prices


def validate_demand_series(demand_series: pd.Series, name: str = "demand") -> None:
    """Validate demand series has no invalid values."""
    if demand_series.isna().any():
        raise ValueError(f"{name} series contains NaN values")
    if np.isinf(demand_series).any():
        raise ValueError(f"{name} series contains infinite values")
    if (demand_series < 0).any():
        raise ValueError(f"{name} series contains negative values")


def calculate_unmet_demand(
    scenario_demand: pd.Series,
    sales: pd.Series
) -> pd.Series:
    """Calculate unmet demand (demand - sales)."""
    return scenario_demand - sales


def calculate_service_level(
    total_sales: float,
    total_demand: float
) -> float:
    """Calculate service level as percentage."""
    if total_demand == 0:
        return 100.0
    return (total_sales / total_demand) * 100.0
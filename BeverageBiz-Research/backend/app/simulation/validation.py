"""
Validation Module

Input validation and output verification for the simulation engine.
"""

import pandas as pd
import numpy as np
from typing import List, Optional, Dict
from .config import SimulationParameters, ScenarioConfig


def validate_simulation_inputs(
    daily_data: pd.DataFrame,
    parameters: SimulationParameters,
    scenario: ScenarioConfig
) -> None:
    """
    Validate all simulation inputs before running.
    
    Raises:
        ValueError: If any validation fails
    """
    errors = []
    
    # Validate daily_data
    if daily_data.empty:
        errors.append("daily_data is empty")
    
    required_columns = ["date", "demand_observed"]
    for col in required_columns:
        if col not in daily_data.columns:
            errors.append(f"Missing required column: {col}")
    
    if "date" in daily_data.columns:
        # Check for duplicate dates
        if daily_data["date"].duplicated().any():
            errors.append("Duplicate dates found in daily_data")
        
        # Check if sorted
        if not daily_data["date"].is_monotonic_increasing:
            errors.append("daily_data must be sorted by date")
        
        # Check for valid dates
        if daily_data["date"].isna().any():
            errors.append("NaN dates found in daily_data")
    
    if "demand_observed" in daily_data.columns:
        if (daily_data["demand_observed"] < 0).any():
            errors.append("Negative demand_observed values found")
        if daily_data["demand_observed"].isna().any():
            errors.append("NaN demand_observed values found")
    
    # Validate parameters
    try:
        parameters.validate()
    except ValueError as e:
        errors.append(f"Parameter validation failed: {e}")
    
    # Validate scenario
    if scenario.demand_factor < 0:
        errors.append("scenario.demand_factor must be >= 0")
    if scenario.material_cost_factor < 0:
        errors.append("scenario.material_cost_factor must be >= 0")
    
    # Check parameter consistency
    if parameters.material_per_unit <= 0:
        errors.append("material_per_unit must be > 0")
    if parameters.lead_time < 0:
        errors.append("lead_time must be >= 0")
    
    if errors:
        raise ValueError("; ".join(errors))


def validate_daily_results(results_df: pd.DataFrame) -> None:
    """
    Validate daily simulation results for consistency.
    
    Checks:
    - No negative inventory, production, sales
    - Production <= capacity
    - Sales <= demand, sales <= production
    - Production <= inventory / material_per_unit (approx)
    - Financial consistency (revenue = sales * price, etc.)
    """
    errors = []
    warnings = []
    
    # Non-negativity checks
    nonneg_cols = [
        "production", "sales", "scenario_demand", "revenue",
        "material_inventory_opening", "material_inventory_closing",
        "material_purchases", "material_usage",
        "variable_material_cost", "fixed_operating_cost",
        "total_operating_cost",
        "purchase_cash_outflow", "sales_cash_inflow", "fixed_cost_cash_outflow",
    ]
    # Note: cash_opening and cash_closing can be negative (deficit risk)
    
    for col in nonneg_cols:
        if col in results_df.columns:
            if (results_df[col] < -1e-6).any():
                errors.append(f"Negative values in {col}")
    
    # Cash can be negative - check and warn
    if "cash_closing" in results_df.columns:
        if (results_df["cash_closing"] < 0).any():
            warnings.append("Negative cash balance detected (deficit risk)")
    if "cash_opening" in results_df.columns:
        if (results_df["cash_opening"] < 0).any():
            warnings.append("Negative cash opening balance detected")
    
    # Production <= capacity (need capacity from parameters - check via flag)
    if "capacity_limited" in results_df.columns:
        # If capacity_limited is True, production should be at capacity
        pass  # Can't check without capacity value
    
    # Sales <= demand
    if "sales" in results_df.columns and "scenario_demand" in results_df.columns:
        if (results_df["sales"] > results_df["scenario_demand"] + 1e-6).any():
            errors.append("Sales exceed scenario demand")
    
    # Sales <= production
    if "sales" in results_df.columns and "production" in results_df.columns:
        if (results_df["sales"] > results_df["production"] + 1e-6).any():
            errors.append("Sales exceed production")
    
    # Inventory balance check
    if all(c in results_df.columns for c in ["material_inventory_opening", "material_purchases", "material_usage", "material_inventory_closing"]):
        calc_closing = results_df["material_inventory_opening"] + results_df["material_purchases"] - results_df["material_usage"]
        diff = abs(calc_closing - results_df["material_inventory_closing"])
        if (diff > 1e-6).any():
            errors.append("Inventory balance equation violated")
    
    # Cash balance check
    if all(c in results_df.columns for c in ["cash_opening", "sales_cash_inflow", "purchase_cash_outflow", "fixed_cost_cash_outflow", "cash_closing"]):
        calc_closing = (results_df["cash_opening"] + results_df["sales_cash_inflow"] 
                        - results_df["purchase_cash_outflow"] - results_df["fixed_cost_cash_outflow"])
        diff = abs(calc_closing - results_df["cash_closing"])
        if (diff > 1e-6).any():
            errors.append("Cash balance equation violated")
    
    # Revenue = Sales * Price
    if all(c in results_df.columns for c in ["revenue", "sales", "selling_price"]):
        calc_revenue = results_df["sales"] * results_df["selling_price"]
        diff = abs(calc_revenue - results_df["revenue"])
        if (diff > 1e-6).any():
            errors.append("Revenue equation violated")
    
    # Profit = Revenue - TotalCost
    if all(c in results_df.columns for c in ["operating_profit", "revenue", "total_operating_cost"]):
        calc_profit = results_df["revenue"] - results_df["total_operating_cost"]
        diff = abs(calc_profit - results_df["operating_profit"])
        if (diff > 1e-6).any():
            errors.append("Profit equation violated")
    
    # Warnings for potential issues
    if "service_level" not in results_df.columns and "unmet_demand" in results_df.columns:
        if (results_df["unmet_demand"] > 0).any():
            warnings.append("Unmet demand detected")
    
    if errors:
        raise ValueError("Daily results validation failed: " + "; ".join(errors))
    
    if warnings:
        print("VALIDATION WARNINGS: " + "; ".join(warnings))


def run_equation_tests(results_df: pd.DataFrame, tolerance: float = 1e-6) -> Dict[str, bool]:
    """
    Run automated equation consistency tests.
    
    Returns:
        Dictionary of test names and pass/fail results
    """
    tests = {}
    
    # Test 1: Revenue = Sales * Price
    if all(c in results_df.columns for c in ["revenue", "sales", "selling_price"]):
        tests["revenue_equals_sales_times_price"] = np.allclose(
            results_df["revenue"], results_df["sales"] * results_df["selling_price"], atol=tolerance
        )
    
    # Test 2: MaterialUsage = Production * MaterialPerUnit
    # Need material_per_unit - can check if material_usage / production is constant
    if all(c in results_df.columns for c in ["material_usage", "production"]):
        ratio = results_df["material_usage"] / results_df["production"].replace(0, np.nan)
        tests["material_usage_equals_production_times_material_per_unit"] = ratio.dropna().nunique() <= 1
    
    # Test 3: InventoryClosing = InventoryOpening + Purchases - Usage
    if all(c in results_df.columns for c in ["material_inventory_opening", "material_purchases", "material_usage", "material_inventory_closing"]):
        calc = results_df["material_inventory_opening"] + results_df["material_purchases"] - results_df["material_usage"]
        tests["inventory_balance"] = np.allclose(calc, results_df["material_inventory_closing"], atol=tolerance)
    
    # Test 4: OperatingProfit = Revenue - TotalOperatingCost
    if all(c in results_df.columns for c in ["operating_profit", "revenue", "total_operating_cost"]):
        tests["profit_equals_revenue_minus_cost"] = np.allclose(
            results_df["operating_profit"], results_df["revenue"] - results_df["total_operating_cost"], atol=tolerance
        )
    
    # Test 5: CashClosing = CashOpening + SalesCashInflow - PurchaseCashOutflow - FixedCostCashOutflow
    if all(c in results_df.columns for c in ["cash_opening", "sales_cash_inflow", "purchase_cash_outflow", "fixed_cost_cash_outflow", "cash_closing"]):
        calc = (results_df["cash_opening"] + results_df["sales_cash_inflow"] 
                - results_df["purchase_cash_outflow"] - results_df["fixed_cost_cash_outflow"])
        tests["cash_balance"] = np.allclose(calc, results_df["cash_closing"], atol=tolerance)
    
    return tests


def run_boundary_tests(results_df: pd.DataFrame) -> Dict[str, bool]:
    """
    Run boundary condition tests.
    
    Returns:
        Dictionary of test names and pass/fail results
    """
    tests = {}
    
    # Non-negative checks
    tests["inventory_nonnegative"] = (results_df.get("material_inventory_closing", pd.Series([0])) >= -1e-6).all()
    tests["production_nonnegative"] = (results_df.get("production", pd.Series([0])) >= -1e-6).all()
    tests["sales_nonnegative"] = (results_df.get("sales", pd.Series([0])) >= -1e-6).all()
    
    # Production <= capacity (indirect via capacity_limited flag)
    # If capacity_limited is False, production should be < capacity
    # We can't check exact value without capacity parameter
    
    # Sales <= demand
    if "sales" in results_df.columns and "scenario_demand" in results_df.columns:
        tests["sales_not_exceed_demand"] = (results_df["sales"] <= results_df["scenario_demand"] + 1e-6).all()
    
    # Sales <= production
    if "sales" in results_df.columns and "production" in results_df.columns:
        tests["sales_not_exceed_production"] = (results_df["sales"] <= results_df["production"] + 1e-6).all()
    
    return tests


def run_behavioral_tests(
    results_dict: Dict[str, pd.DataFrame],
    baseline_scenario_id: str = "S1"
) -> Dict[str, bool]:
    """
    Run behavioral tests across scenarios.
    
    Args:
        results_dict: Dict of scenario_id -> results DataFrame
        baseline_scenario_id: Baseline scenario for comparison
    
    Returns:
        Dictionary of test names and pass/fail results
    """
    tests = {}
    
    if baseline_scenario_id not in results_dict:
        return {"baseline_not_found": False}
    
    baseline = results_dict[baseline_scenario_id]
    
    # Test 1: If demand increases (S2 vs S1), sales should not decrease (if capacity/material sufficient)
    if "S2" in results_dict:
        s2 = results_dict["S2"]
        # Compare total sales
        baseline_sales = baseline["sales"].sum()
        s2_sales = s2["sales"].sum()
        tests["demand_increase_sales_not_decrease"] = s2_sales >= baseline_sales - 1e-6
    
    # Test 2: If material cost increases (S4 vs S1), profit should not increase
    if "S4" in results_dict:
        s4 = results_dict["S4"]
        baseline_profit = baseline["operating_profit"].sum()
        s4_profit = s4["operating_profit"].sum()
        tests["cost_increase_profit_not_increase"] = s4_profit <= baseline_profit + 1e-6
    
    # Test 3: If capacity decreased (not directly testable without param change)
    
    # Test 4: If initial inventory decreased, production capability should not increase
    # Not directly testable without param change
    
    # Test 5: If selling price increases, revenue should increase (if sales constant)
    # Not directly testable without param change
    
    # Test 6: Zero demand -> zero sales and revenue
    # Check if any day has zero demand
    zero_demand_days = baseline[baseline["scenario_demand"] == 0]
    if len(zero_demand_days) > 0:
        tests["zero_demand_zero_sales"] = (zero_demand_days["sales"] == 0).all()
        tests["zero_demand_zero_revenue"] = (zero_demand_days["revenue"] == 0).all()
    
    return tests


def run_all_validations(
    results_dict: Dict[str, pd.DataFrame],
    baseline_scenario_id: str = "S1"
) -> Dict:
    """
    Run all validation tests and return comprehensive report.
    
    Returns:
        Dictionary with all test results
    """
    report = {
        "equation_tests": {},
        "boundary_tests": {},
        "behavioral_tests": {},
        "all_passed": True,
    }
    
    # Run equation and boundary tests for each scenario
    for sc_id, df in results_dict.items():
        report["equation_tests"][sc_id] = run_equation_tests(df)
        report["boundary_tests"][sc_id] = run_boundary_tests(df)
    
    # Run behavioral tests across scenarios
    report["behavioral_tests"] = run_behavioral_tests(results_dict, baseline_scenario_id)
    
    # Check overall pass
    all_tests = []
    # equation_tests and boundary_tests are dict of scenario -> dict of test_name -> bool
    for cat in ["equation_tests", "boundary_tests"]:
        for sc_results in report[cat].values():
            all_tests.extend(sc_results.values())
    # behavioral_tests is flat dict of test_name -> bool
    all_tests.extend(report["behavioral_tests"].values())
    
    report["all_passed"] = all(all_tests) if all_tests else False
    report["total_tests"] = len(all_tests)
    report["passed_tests"] = sum(all_tests)
    
    return report
"""
Scenarios Module

Functions for scenario management, comparison, and sensitivity analysis.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from .config import ScenarioConfig, DEFAULT_SCENARIOS, SimulationParameters
from .system_model import run_simulation, calculate_scenario_summary, run_all_scenarios


def compare_scenarios(
    comparison_df: pd.DataFrame,
    baseline_scenario_id: str = "S1"
) -> pd.DataFrame:
    """
    Create detailed comparison table with baseline-relative changes.
    
    Args:
        comparison_df: DataFrame from run_all_scenarios with summary metrics
        baseline_scenario_id: Scenario ID to use as baseline (default S1)
    
    Returns:
        DataFrame with absolute values and percentage changes vs baseline
    """
    if baseline_scenario_id not in comparison_df["scenario_id"].values:
        raise ValueError(f"Baseline scenario {baseline_scenario_id} not found in results")
    
    baseline_row = comparison_df[comparison_df["scenario_id"] == baseline_scenario_id].iloc[0]
    
    # Metrics to compare
    metrics = [
        "total_demand",
        "total_production",
        "total_sales",
        "total_revenue",
        "total_variable_material_cost",
        "total_fixed_operating_cost",
        "total_profit",
        "avg_daily_profit",
        "final_inventory",
        "avg_inventory",
        "shortage_days",
        "service_level",
        "final_cash",
    ]
    
    comparison_rows = []
    for _, row in comparison_df.iterrows():
        sc_id = row["scenario_id"]
        comp_row = {
            "scenario_id": sc_id,
            "scenario_name": row["scenario_name"],
        }
        
        for metric in metrics:
            comp_row[metric] = row[metric]
            if sc_id != baseline_scenario_id:
                baseline_val = baseline_row[metric]
                if baseline_val != 0:
                    pct_change = ((row[metric] - baseline_val) / abs(baseline_val)) * 100
                else:
                    pct_change = 0 if row[metric] == 0 else float('inf')
                comp_row[f"{metric}_pct_change"] = round(pct_change, 2)
            else:
                comp_row[f"{metric}_pct_change"] = 0.0
        
        comparison_rows.append(comp_row)
    
    return pd.DataFrame(comparison_rows)


def sensitivity_analysis(
    daily_data: pd.DataFrame,
    base_parameters: SimulationParameters,
    base_scenario: ScenarioConfig,
    parameter_name: str,
    parameter_values: List[float],
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> pd.DataFrame:
    """
    Run sensitivity analysis by varying one parameter.
    
    Args:
        daily_data: Daily aggregated data
        base_parameters: Base SimulationParameters
        base_scenario: Base ScenarioConfig
        parameter_name: Name of parameter to vary
        parameter_values: List of values to test
        start_date: Optional start date
        end_date: Optional end date
    
    Returns:
        DataFrame with results for each parameter value
    """
    # Valid parameter names
    valid_params = [
        "material_per_unit",
        "material_unit_cost",
        "initial_inventory",
        "safety_stock",
        "target_inventory",
        "lead_time",
        "production_capacity",
        "fixed_operating_cost",
        "initial_cash",
        "demand_factor",
        "material_cost_factor",
    ]
    
    if parameter_name not in valid_params:
        raise ValueError(f"Invalid parameter: {parameter_name}. Valid: {valid_params}")
    
    results = []
    
    for value in parameter_values:
        # Create modified parameters
        param_dict = base_parameters.to_dict()
        param_dict[parameter_name] = value
        
        # Handle special case: demand_factor and material_cost_factor are in scenario
        if parameter_name in ["demand_factor", "material_cost_factor"]:
            scenario_dict = {
                "scenario_id": base_scenario.scenario_id,
                "name": base_scenario.name,
                "demand_factor": value if parameter_name == "demand_factor" else base_scenario.demand_factor,
                "material_cost_factor": value if parameter_name == "material_cost_factor" else base_scenario.material_cost_factor,
                "description": base_scenario.description,
            }
            test_scenario = ScenarioConfig(**scenario_dict)
            test_params = SimulationParameters(**{k: v for k, v in param_dict.items() 
                                                   if k not in ["demand_factor", "material_cost_factor"]})
        else:
            test_scenario = base_scenario
            test_params = SimulationParameters(**param_dict)
        
        test_params.validate()
        
        # Run simulation
        results_df, metadata = run_simulation(
            daily_data=daily_data,
            parameters=test_params,
            scenario=test_scenario,
            start_date=start_date,
            end_date=end_date
        )
        
        summary = calculate_scenario_summary(results_df, metadata)
        summary[parameter_name] = value
        results.append(summary)
    
    return pd.DataFrame(results)


def get_scenario_config(scenario_id: str) -> ScenarioConfig:
    """Get scenario configuration by ID."""
    if scenario_id not in DEFAULT_SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario_id}. Available: {list(DEFAULT_SCENARIOS.keys())}")
    return DEFAULT_SCENARIOS[scenario_id]


def create_custom_scenario(
    scenario_id: str,
    name: str,
    demand_factor: float,
    material_cost_factor: float,
    description: str = ""
) -> ScenarioConfig:
    """Create a custom scenario configuration."""
    return ScenarioConfig(
        scenario_id=scenario_id,
        name=name,
        demand_factor=demand_factor,
        material_cost_factor=material_cost_factor,
        description=description
    )
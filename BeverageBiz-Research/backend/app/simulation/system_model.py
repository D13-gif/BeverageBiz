"""
System Model Module

Main simulation engine that orchestrates all sub-modules to run
the complete dynamic system simulation.
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import uuid

from .config import SimulationParameters, ScenarioConfig, SimulationMetadata, DEFAULT_SCENARIOS
from .demand import prepare_demand_series, get_selling_price_series, calculate_unmet_demand, calculate_service_level
from .inventory import (
    calculate_reorder_point,
    calculate_purchase_quantity,
    update_inventory,
    calculate_average_daily_usage
)
from .production import calculate_production, calculate_sales, calculate_material_usage
from .finance import (
    calculate_revenue,
    calculate_variable_material_cost,
    calculate_total_operating_cost,
    calculate_operating_profit,
    calculate_cash_flow,
    validate_financial_consistency
)
from .validation import validate_simulation_inputs, validate_daily_results


def run_simulation(
    daily_data: pd.DataFrame,
    parameters: SimulationParameters,
    scenario: ScenarioConfig,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    experiment_id: Optional[str] = None
) -> Tuple[pd.DataFrame, SimulationMetadata]:
    """
    Run complete dynamic system simulation.
    
    Args:
        daily_data: DataFrame with daily aggregated data (date, demand_observed, revenue_observed, 
                    transaction_count, average_price, day_of_week, day_index)
        parameters: SimulationParameters object
        scenario: ScenarioConfig object
        start_date: Optional start date filter (YYYY-MM-DD)
        end_date: Optional end date filter (YYYY-MM-DD)
        experiment_id: Optional experiment ID (auto-generated if not provided)
    
    Returns:
        Tuple of (results DataFrame, SimulationMetadata)
    """
    # Validate inputs
    validate_simulation_inputs(daily_data, parameters, scenario)
    
    # Filter date range if specified
    df = daily_data.copy()
    if start_date:
        df = df[df["date"] >= start_date]
    if end_date:
        df = df[df["date"] <= end_date]
    
    if df.empty:
        raise ValueError("No data in selected date range")
    
    # Ensure sorted by date
    df = df.sort_values("date").reset_index(drop=True)
    
    # Generate experiment ID if not provided
    if experiment_id is None:
        experiment_id = f"exp_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
    
    # Prepare demand series with scenario factor
    demand_df = prepare_demand_series(df, scenario)
    
    # Get selling price series (from observed data)
    selling_prices = get_selling_price_series(df)
    
    # Initialize state variables
    inventory = parameters.initial_inventory
    cash = parameters.initial_cash
    
    # Calculate initial reorder point (using first few days average usage estimate)
    # We'll update ROP dynamically based on actual usage
    initial_avg_usage = parameters.initial_inventory / 10  # rough estimate: 10 days of inventory
    reorder_point = calculate_reorder_point(
        initial_avg_usage,
        parameters.lead_time,
        parameters.safety_stock
    )
    
    # Material cost with scenario factor
    effective_material_cost = parameters.material_unit_cost * scenario.material_cost_factor
    
    # Storage for daily results
    daily_results = []
    
    # Track usage history for dynamic ROP
    usage_history = []
    
    for idx, row in df.iterrows():
        date_val = row["date"]
        demand_observed = row["demand_observed"]
        scenario_demand = demand_df.iloc[idx]["scenario_demand"]
        selling_price = selling_prices.iloc[idx] if idx < len(selling_prices) else 0.0
        
        # Store opening inventory
        inventory_opening = inventory
        
        # 1. Calculate production (limited by demand, capacity, material)
        production, capacity_limited, inventory_limited = calculate_production(
            demand=scenario_demand,
            capacity=parameters.production_capacity,
            inventory=inventory,
            material_per_unit=parameters.material_per_unit
        )
        
        # 2. Calculate sales
        sales = calculate_sales(scenario_demand, production)
        
        # 3. Calculate material usage
        material_usage = calculate_material_usage(production, parameters.material_per_unit)
        
        # 4. Calculate reorder point (use running average of actual usage)
        if len(usage_history) > 0:
            avg_usage = calculate_average_daily_usage(pd.Series(usage_history))
            reorder_point = calculate_reorder_point(
                avg_usage,
                parameters.lead_time,
                parameters.safety_stock
            )
        
        # 5. Calculate purchase quantity
        material_purchases = calculate_purchase_quantity(
            current_inventory=inventory,
            reorder_point=reorder_point,
            target_inventory=parameters.target_inventory
        )
        
        # 6. Update inventory (purchases arrive same day in base model)
        inventory_closing = update_inventory(inventory, material_purchases, material_usage)
        
        # 7. Calculate financials
        revenue = calculate_revenue(sales, selling_price)
        variable_material_cost = calculate_variable_material_cost(material_usage, effective_material_cost)
        total_operating_cost = calculate_total_operating_cost(variable_material_cost, parameters.fixed_operating_cost)
        operating_profit = calculate_operating_profit(revenue, total_operating_cost)
        
        # 8. Calculate cash flow
        cash_closing, sales_cash_inflow, purchase_cash_outflow, fixed_cost_cash_outflow = calculate_cash_flow(
            cash_opening=cash,
            revenue=revenue,
            material_purchases=material_purchases,
            material_unit_cost=effective_material_cost,
            fixed_operating_cost=parameters.fixed_operating_cost
        )
        
        # 9. Unmet demand
        unmet_demand = scenario_demand - sales
        
        # Validate financial consistency
        validate_financial_consistency(
            revenue=revenue,
            sales=sales,
            selling_price=selling_price,
            material_usage=material_usage,
            production=production,
            material_per_unit=parameters.material_per_unit,
            operating_profit=operating_profit,
            total_operating_cost=total_operating_cost,
            variable_material_cost=variable_material_cost,
            fixed_operating_cost=parameters.fixed_operating_cost
        )
        
        # Store daily result
        daily_results.append({
            "date": date_val,
            "demand_observed": demand_observed,
            "scenario_demand": scenario_demand,
            "production": production,
            "sales": sales,
            "selling_price": selling_price,
            "revenue": revenue,
            "material_inventory_opening": inventory_opening,
            "material_purchases": material_purchases,
            "material_usage": material_usage,
            "material_inventory_closing": inventory_closing,
            "variable_material_cost": variable_material_cost,
            "fixed_operating_cost": parameters.fixed_operating_cost,
            "total_operating_cost": total_operating_cost,
            "operating_profit": operating_profit,
            "cash_opening": cash,
            "purchase_cash_outflow": purchase_cash_outflow,
            "sales_cash_inflow": sales_cash_inflow,
            "fixed_cost_cash_outflow": fixed_cost_cash_outflow,
            "cash_closing": cash_closing,
            "capacity_limited": capacity_limited,
            "inventory_limited": inventory_limited,
            "unmet_demand": unmet_demand,
        })
        
        # Update state for next iteration
        inventory = inventory_closing
        cash = cash_closing
        usage_history.append(material_usage)
    
    # Create results DataFrame
    results_df = pd.DataFrame(daily_results)
    
    # Create metadata
    execution_time = datetime.now().isoformat()
    metadata = SimulationMetadata(
        experiment_id=experiment_id,
        scenario_id=scenario.scenario_id,
        scenario_name=scenario.name,
        start_date=pd.to_datetime(results_df["date"].iloc[0]).date(),
        end_date=pd.to_datetime(results_df["date"].iloc[-1]).date(),
        execution_time=execution_time,
        model_version="1.0",
        parameters=parameters.to_dict(),
        num_days=len(results_df)
    )
    
    # Validate daily results
    validate_daily_results(results_df)
    
    return results_df, metadata


def calculate_scenario_summary(results_df: pd.DataFrame, metadata: SimulationMetadata) -> Dict:
    """
    Calculate summary metrics for a scenario.
    
    Returns:
        Dictionary with all required summary metrics per specification.
    """
    total_demand = results_df["scenario_demand"].sum()
    total_production = results_df["production"].sum()
    total_sales = results_df["sales"].sum()
    total_revenue = results_df["revenue"].sum()
    total_variable_cost = results_df["variable_material_cost"].sum()
    total_fixed_cost = results_df["fixed_operating_cost"].sum()
    total_profit = results_df["operating_profit"].sum()
    avg_daily_profit = total_profit / len(results_df) if len(results_df) > 0 else 0
    final_inventory = results_df["material_inventory_closing"].iloc[-1]
    avg_inventory = results_df["material_inventory_closing"].mean()
    shortage_days = ((results_df["capacity_limited"]) | (results_df["inventory_limited"])).sum()
    service_level = calculate_service_level(total_sales, total_demand)
    final_cash = results_df["cash_closing"].iloc[-1]
    
    return {
        "experiment_id": metadata.experiment_id,
        "scenario_id": metadata.scenario_id,
        "scenario_name": metadata.scenario_name,
        "total_demand": total_demand,
        "total_production": total_production,
        "total_sales": total_sales,
        "total_revenue": total_revenue,
        "total_variable_material_cost": total_variable_cost,
        "total_fixed_operating_cost": total_fixed_cost,
        "total_profit": total_profit,
        "avg_daily_profit": avg_daily_profit,
        "final_inventory": final_inventory,
        "avg_inventory": avg_inventory,
        "shortage_days": int(shortage_days),
        "service_level": service_level,
        "final_cash": final_cash,
        "num_days": metadata.num_days,
        "start_date": metadata.start_date,
        "end_date": metadata.end_date,
    }


def run_all_scenarios(
    daily_data: pd.DataFrame,
    parameters: SimulationParameters,
    scenarios: Optional[Dict[str, ScenarioConfig]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> Tuple[Dict[str, pd.DataFrame], Dict[str, SimulationMetadata], pd.DataFrame]:
    """
    Run simulation for all scenarios and return comparison table.
    
    Args:
        daily_data: Daily aggregated data
        parameters: Base simulation parameters
        scenarios: Dict of scenarios (uses DEFAULT_SCENARIOS if None)
        start_date: Optional start date
        end_date: Optional end date
    
    Returns:
        Tuple of (results_dict, metadata_dict, comparison_df)
    """
    if scenarios is None:
        scenarios = DEFAULT_SCENARIOS
    
    results_dict = {}
    metadata_dict = {}
    summaries = []
    
    for scenario_id, scenario in scenarios.items():
        # Create scenario-specific parameters
        scenario_params = SimulationParameters(
            material_per_unit=parameters.material_per_unit,
            material_unit_cost=parameters.material_unit_cost,
            initial_inventory=parameters.initial_inventory,
            safety_stock=parameters.safety_stock,
            target_inventory=parameters.target_inventory,
            lead_time=parameters.lead_time,
            production_capacity=parameters.production_capacity,
            fixed_operating_cost=parameters.fixed_operating_cost,
            initial_cash=parameters.initial_cash,
            demand_factor=scenario.demand_factor,
            material_cost_factor=scenario.material_cost_factor,
        )
        scenario_params.validate()
        
        results_df, metadata = run_simulation(
            daily_data=daily_data,
            parameters=scenario_params,
            scenario=scenario,
            start_date=start_date,
            end_date=end_date
        )
        
        results_dict[scenario_id] = results_df
        metadata_dict[scenario_id] = metadata
        summaries.append(calculate_scenario_summary(results_df, metadata))
    
    comparison_df = pd.DataFrame(summaries)
    return results_dict, metadata_dict, comparison_df
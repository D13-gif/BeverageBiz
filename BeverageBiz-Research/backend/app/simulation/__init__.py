"""
BeverageBiz Simulation Engine

Modular dynamic system simulation for coffee shop profitability analysis.
"""

from .config import (
    SimulationParameters,
    ScenarioConfig,
    SimulationMetadata,
    DEFAULT_SCENARIOS,
)
from .demand import (
    prepare_demand_series,
    get_selling_price_series,
    calculate_unmet_demand,
    calculate_service_level,
)
from .inventory import (
    calculate_reorder_point,
    calculate_purchase_quantity,
    calculate_available_production_by_material,
    update_inventory,
    calculate_average_daily_usage,
)
from .production import (
    calculate_production,
    calculate_sales,
    calculate_material_usage,
)
from .finance import (
    calculate_revenue,
    calculate_variable_material_cost,
    calculate_total_operating_cost,
    calculate_operating_profit,
    calculate_cash_flow,
    validate_financial_consistency,
)
from .system_model import (
    run_simulation,
    calculate_scenario_summary,
    run_all_scenarios,
)
from .scenarios import (
    compare_scenarios,
    sensitivity_analysis,
    get_scenario_config,
    create_custom_scenario,
)
from .validation import (
    validate_simulation_inputs,
    validate_daily_results,
    run_equation_tests,
    run_boundary_tests,
    run_behavioral_tests,
    run_all_validations,
)

__version__ = "1.0.0"

__all__ = [
    # Config
    "SimulationParameters",
    "ScenarioConfig",
    "SimulationMetadata",
    "DEFAULT_SCENARIOS",
    # Demand
    "prepare_demand_series",
    "get_selling_price_series",
    "calculate_unmet_demand",
    "calculate_service_level",
    # Inventory
    "calculate_reorder_point",
    "calculate_purchase_quantity",
    "calculate_available_production_by_material",
    "update_inventory",
    "calculate_average_daily_usage",
    # Production
    "calculate_production",
    "calculate_sales",
    "calculate_material_usage",
    # Finance
    "calculate_revenue",
    "calculate_variable_material_cost",
    "calculate_total_operating_cost",
    "calculate_operating_profit",
    "calculate_cash_flow",
    "validate_financial_consistency",
    # System Model
    "run_simulation",
    "calculate_scenario_summary",
    "run_all_scenarios",
    # Scenarios
    "compare_scenarios",
    "sensitivity_analysis",
    "get_scenario_config",
    "create_custom_scenario",
    # Validation
    "validate_simulation_inputs",
    "validate_daily_results",
    "run_equation_tests",
    "run_boundary_tests",
    "run_behavioral_tests",
    "run_all_validations",
]
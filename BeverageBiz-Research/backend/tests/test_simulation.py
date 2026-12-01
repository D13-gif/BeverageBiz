from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

from app.simulation import (
    SimulationParameters,
    run_all_scenarios,
    run_all_validations,
)


def test_processed_dataset_and_scenario_validation():
    project_dir = Path(__file__).resolve().parents[2]
    daily = pd.read_csv(project_dir / "dataset" / "processed" / "coffee_daily_dataset.csv")
    daily["date"] = pd.to_datetime(daily["date"])

    results, _, comparison = run_all_scenarios(daily, SimulationParameters())
    report = run_all_validations(results)

    assert len(comparison) == 6
    assert report["all_passed"] is True
    assert comparison.loc[comparison["scenario_id"] == "S1", "total_demand"].iloc[0] == 89250


def test_api_health_and_observed_data():
    from app.main import app

    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["status"] == "healthy"

        observed = client.get("/api/observed-daily")
        assert observed.status_code == 200
        assert len(observed.json()["rows"]) == 181

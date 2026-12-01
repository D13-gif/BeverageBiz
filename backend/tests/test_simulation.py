from pathlib import Path
from uuid import uuid4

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

        dashboard = client.get("/api/dashboard")
        assert dashboard.status_code == 200
        assert dashboard.json()["total_days"] == 181

        observed = client.get("/api/observed-daily")
        assert observed.status_code == 200
        assert len(observed.json()["rows"]) == 181

        defaults = client.get("/api/parameters/default")
        assert defaults.status_code == 200
        assert defaults.json()["id"] == "builtin-default"

        scenarios = client.get("/api/scenarios")
        assert scenarios.status_code == 200
        assert {item.get("scenario_id", item["id"]) for item in scenarios.json()} == {
            "S1", "S2", "S3", "S4", "S5", "S6",
        }

        preflight = client.options(
            "/api/dashboard",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "GET",
            },
        )
        assert preflight.status_code == 200
        assert preflight.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_upload_reports_missing_durable_storage_on_vercel(monkeypatch):
    from app.main import app

    monkeypatch.setenv("VERCEL", "1")
    with TestClient(app) as client:
        response = client.post(
            "/api/datasets/upload",
            data={"name": "temporary upload"},
            files={"file": ("sample.csv", b"not persisted", "text/csv")},
        )
    assert response.status_code == 503
    assert "durable object storage" in response.json()["detail"]


def test_dataset_preview_saved_run_history_and_reference_edit():
    from app.database import SessionLocal
    from app.main import app
    from app.schemas import ResearchReference, SimulationRun

    run_id = None
    reference_id = None
    try:
        with TestClient(app) as client:
            preview = client.get("/api/datasets/builtin-coffee-2023/preview?limit=3")
            assert preview.status_code == 200
            assert preview.json()["row_count"] == 181
            assert len(preview.json()["preview"]) == 3

            run_response = client.post("/api/simulation/run-saved", json={
                "experiment_id": f"test-{uuid4()}",
                "scenario_id": "S1",
                "dataset_id": "builtin-coffee-2023",
                "parameters_id": "builtin-default",
                "start_date": "2023-01-01",
                "end_date": "2023-01-02",
            })
            assert run_response.status_code == 200, run_response.text
            run = run_response.json()
            run_id = run["id"]
            assert run["num_days"] == 2
            assert run["parameters_snapshot"]["material_unit_cost"] == 0.8
            assert client.get("/api/simulation/runs").json()[0]["id"] == run_id
            assert len(client.get(f"/api/simulation/{run_id}/results").json()) == 2

            exported = client.post("/api/reports/export", json={
                "run_ids": [run_id],
                "format": "csv",
                "include_daily": True,
            })
            assert exported.status_code == 200
            assert "attachment; filename=simulation_export.csv" in exported.headers["content-disposition"]
            assert b"--- DAILY RESULTS ---" in exported.content

            reference = client.post("/api/references", json={
                "title": f"Integration test {uuid4()}",
                "url": "https://example.org/reference",
            })
            assert reference.status_code == 200, reference.text
            reference_id = reference.json()["id"]
            updated = client.put(f"/api/references/{reference_id}", json={"authors": "Verified authors"})
            assert updated.status_code == 200
            assert updated.json()["authors"] == "Verified authors"
    finally:
        db = SessionLocal()
        try:
            if run_id:
                saved_run = db.query(SimulationRun).filter_by(id=run_id).first()
                if saved_run:
                    db.delete(saved_run)
            if reference_id:
                reference = db.query(ResearchReference).filter_by(id=reference_id).first()
                if reference:
                    db.delete(reference)
            db.commit()
        finally:
            db.close()

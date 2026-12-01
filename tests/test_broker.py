import random
import pytest
from app.app import create_app
from app.provider.fake_provider import provider


@pytest.fixture
def client(tmp_path):
    # Seed 100 guarantees deterministic 4-8 min boot without hitting 3% boot failure or 4% outage
    provider.rng = random.Random(100)

    db_file = tmp_path / "test_broker.db"
    app = create_app(db_uri=f"sqlite:///{db_file}")
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client, str(db_file)


def test_healthz(client):
    http, _ = client
    resp = http.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_idempotent_job_submission(client):
    http, _ = client
    payload = {
        "client_key": "unique-job-001",
        "team": "vision",
        "gpus": 1,
        "estimated_minutes": 30.0,
        "priority": "normal",
    }
    r1 = http.post("/jobs", json=payload)
    r2 = http.post("/jobs", json=payload)
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.get_json()["job_id"] == r2.get_json()["job_id"]
    assert len(http.get("/jobs").get_json()) == 1


def test_scheduling_completion_and_idle_reaper(client):
    http, _ = client
    job = http.post(
        "/jobs",
        json={
            "client_key": "job-run-1",
            "team": "nlp",
            "gpus": 1,
            "estimated_minutes": 10.0,
            "priority": "high",
        },
    ).get_json()

    # Advance 9 minutes so provisioning node becomes ready and job starts
    http.post("/nodes/sim/advance", json={"minutes": 9})
    updated_job = http.get(f"/jobs/{job['job_id']}").get_json()
    assert updated_job["status"] == "running"

    # Complete the job
    done_job = http.post(f"/jobs/{job['job_id']}/complete", json={"status": "succeeded"}).get_json()
    assert done_job["status"] == "succeeded"

    # Advance 6 minutes (> 5 min idle timeout) -> idle reaper terminates node
    http.post("/nodes/sim/advance", json={"minutes": 6})
    nodes = http.get("/nodes").get_json()
    assert len(nodes) == 1
    assert nodes[0]["status"] == "terminated"

    # Verify cost report
    costs = http.get("/reports/costs").get_json()
    assert costs["total_cluster_cost"] > 0
    assert costs["teams"][0]["team"] == "nlp"


def test_restart_safety(client):
    http, db_file = client
    http.post(
        "/jobs",
        json={
            "client_key": "persist-job",
            "team": "core",
            "gpus": 4,
            "estimated_minutes": 60.0,
        },
    )
    http.post("/nodes/sim/advance", json={"minutes": 10})
    t_before = http.get("/healthz").get_json()["current_time"]

    restarted_app = create_app(db_uri=f"sqlite:///{db_file}")
    restarted_app.config["TESTING"] = True
    with restarted_app.test_client() as http2:
        t_after = http2.get("/healthz").get_json()["current_time"]
        assert t_after == t_before
        jobs = http2.get("/jobs").get_json()
        assert len(jobs) == 1
        assert jobs[0]["status"] == "running"

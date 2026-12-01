from app.db import db


class JobModel(db.Model):
    __tablename__ = "jobs"

    job_id = db.Column(db.String(36), primary_key=True)
    client_key = db.Column(db.String(128), unique=True, nullable=False, index=True)
    team = db.Column(db.String(64), nullable=False)
    gpus = db.Column(db.Integer, nullable=False)
    estimated_minutes = db.Column(db.Float, nullable=False)
    priority = db.Column(db.String(16), nullable=False, default="normal")  # low, normal, high
    status = db.Column(db.String(20), nullable=False, default="queued")  # queued, running, succeeded, failed, cancelled

    node_id = db.Column(db.String(36), db.ForeignKey("nodes.node_id"), nullable=True)
    submitted_at = db.Column(db.DateTime, nullable=False)
    started_at = db.Column(db.DateTime, nullable=True)
    ended_at = db.Column(db.DateTime, nullable=True)

    node = db.relationship("NodeModel", back_populates="jobs")


class SimulationStateModel(db.Model):
    __tablename__ = "simulation_state"

    id = db.Column(db.Integer, primary_key=True)
    current_time = db.Column(db.DateTime, nullable=False)
    policy = db.Column(db.String(20), nullable=False, default="isolated")  # isolated | bin_packed
    idle_timeout_minutes = db.Column(db.Float, nullable=False, default=5.0)
    capacity_outage_until = db.Column(db.DateTime, nullable=True)

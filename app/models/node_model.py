from app.db import db


class NodeModel(db.Model):
    __tablename__ = "nodes"

    node_id = db.Column(db.String(36), primary_key=True)
    node_type = db.Column(db.String(16), nullable=False)
    total_gpus = db.Column(db.Integer, nullable=False)
    hourly_rate = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="provisioning")  # provisioning, ready, failed, terminated
    assigned_team = db.Column(db.String(64), nullable=True)

    launched_at = db.Column(db.DateTime, nullable=False)
    boot_duration_minutes = db.Column(db.Float, nullable=False)
    will_fail_boot = db.Column(db.Boolean, nullable=False, default=False)

    ready_at = db.Column(db.DateTime, nullable=True)
    terminated_at = db.Column(db.DateTime, nullable=True)
    idle_since = db.Column(db.DateTime, nullable=True)

    jobs = db.relationship("JobModel", back_populates="node", lazy="dynamic")

    @property
    def free_gpus(self) -> int:
        if self.status != "ready":
            return 0
        used = sum(j.gpus for j in self.jobs if j.status == "running")
        return self.total_gpus - used

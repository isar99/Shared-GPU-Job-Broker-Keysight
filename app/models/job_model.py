from ..db import db

class JobModel(db.Model):
    __tablename__ = "jobs"
    id = db.Column(db.Integer, primary_key=True)
    team = db.Column(db.String(80), nullable=False)
    required_gpus = db.Column(db.Integer, nullable=False)
    estimated_minutes = db.Column(db.Integer, nullable=False)
    priority = db.Column(db.String(20), default="normal")
    status = db.Column(db.String(20), default="queued")


from ..db import db


class NodeModel(db.Model):
    __tablename__ = "nodes"
    id = db.Column(db.Integer, primary_key=True)
    node_type = db.Column(db.String(20), nullable=False)
    total_gpus = db.Column(db.Integer, nullable=False)
    used_gpus = db.Column(db.Integer, default=0)
    status = db.Column(db.String, default="launching")
    launched_at = db.Column(db.DateTime)
    ready_at = db.Column(db.DateTime)

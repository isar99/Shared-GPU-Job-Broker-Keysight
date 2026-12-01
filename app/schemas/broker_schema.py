from marshmallow import Schema, fields, validate


class JobSubmitSchema(Schema):
    client_key = fields.Str(required=True, validate=validate.Length(min=1))
    team = fields.Str(required=True, validate=validate.Length(min=1))
    gpus = fields.Int(required=True, validate=validate.OneOf([1, 2, 4, 8]))
    estimated_minutes = fields.Float(required=True, validate=validate.Range(min=0.01))
    priority = fields.Str(load_default="normal", validate=validate.OneOf(["low", "normal", "high"]))


class JobQuerySchema(Schema):
    status = fields.Str(validate=validate.OneOf(["queued", "running", "succeeded", "failed", "cancelled"]))


class JobCompleteSchema(Schema):
    status = fields.Str(load_default="succeeded", validate=validate.OneOf(["succeeded", "failed"]))


class JobSchema(Schema):
    job_id = fields.Str(dump_only=True)
    client_key = fields.Str()
    team = fields.Str()
    gpus = fields.Int()
    estimated_minutes = fields.Float()
    priority = fields.Str()
    status = fields.Str()
    node_id = fields.Str(allow_none=True)
    submitted_at = fields.DateTime()
    started_at = fields.DateTime(allow_none=True)
    ended_at = fields.DateTime(allow_none=True)


class NodeSchema(Schema):
    node_id = fields.Str(dump_only=True)
    node_type = fields.Str()
    total_gpus = fields.Int()
    free_gpus = fields.Int()
    hourly_rate = fields.Float()
    status = fields.Str()
    assigned_team = fields.Str(allow_none=True)
    launched_at = fields.DateTime()
    ready_at = fields.DateTime(allow_none=True)
    terminated_at = fields.DateTime(allow_none=True)
    idle_since = fields.DateTime(allow_none=True)


class AdvanceClockSchema(Schema):
    minutes = fields.Float(required=True, validate=validate.Range(min=0.01))


class CostQuerySchema(Schema):
    start_time = fields.DateTime(required=False)
    end_time = fields.DateTime(required=False)


class TeamCostSchema(Schema):
    team = fields.Str()
    gpu_hours = fields.Float()
    direct_cost = fields.Float()
    attributed_idle_cost = fields.Float()
    total_cost = fields.Float()


class CostReportSchema(Schema):
    window_start = fields.DateTime()
    window_end = fields.DateTime()
    total_cluster_cost = fields.Float()
    total_idle_cost = fields.Float()
    teams = fields.List(fields.Nested(TeamCostSchema))

from marshmallow import Schema, fields, validate
from ..const import JOBS_REQUIRED_GPUS, JOBS_PRIORITY

class JobSchema(Schema):
    job_id = fields.Int(dump_only=True)
    team = fields.Str(required=True)
    required_gpus = fields.Int(
        required=True,
        validate = validate.OneOf(JOBS_REQUIRED_GPUS)
    )
    estimated_minutes = fields.Int(
        required=True,
        validate = validate.Range(min=1)
    )
    priority = fields.Str(
        load_default = "normal",
        validate = validate.OneOf(JOBS_PRIORITY)
    )

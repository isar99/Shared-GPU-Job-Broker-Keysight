from marshmallow import Schema, fields, validate
from ..const import NODE_TYPES

class NodeSchema(Schema):
    node_type = fields.Str(
        required=True,
        validate=validate.OneOf(list(NODE_TYPES.keys()))
    )


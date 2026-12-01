from flask.views import MethodView
from flask_smorest import Blueprint
from ..schemas.node_schema import NodeSchema
from ..models.node_model import NodeModel

blp = Blueprint("Nodes", "nodes", description="operations in nodes")

@blp.route("/nodes")
class Node(MethodView):
    @blp.response(200, NodeSchema(many=True))
    def get(self):
        nodes = NodeModel.query.all()
        return nodes


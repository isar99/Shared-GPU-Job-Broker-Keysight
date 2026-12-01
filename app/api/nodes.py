from flask.views import MethodView
from flask_smorest import Blueprint, abort
from app.schemas.broker_schema import AdvanceClockSchema, NodeSchema
from app.services.node_service import NodeService
from app.services.simulation_service import SimulationService

blp = Blueprint("nodes", "nodes", url_prefix="/nodes", description="Cluster nodes and simulated clock")


@blp.route("")
class NodeCollection(MethodView):
    @blp.response(200, NodeSchema(many=True))
    def get(self):
        return NodeService.list_nodes()


@blp.route("/<string:node_id>")
class NodeResource(MethodView):
    @blp.response(200, NodeSchema)
    def get(self, node_id):
        node = NodeService.get_node(node_id)
        if not node:
            abort(404, message=f"Node {node_id} not found")
        return node


@blp.route("/sim/advance")
class SimulationClockResource(MethodView):
    @blp.arguments(AdvanceClockSchema)
    @blp.response(200)
    def post(self, payload):
        return SimulationService.advance_time(payload["minutes"])

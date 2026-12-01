from app.models.node_model import NodeModel


class NodeService:
    @staticmethod
    def list_nodes() -> list[NodeModel]:
        return NodeModel.query.order_by(NodeModel.launched_at.asc()).all()

    @staticmethod
    def get_node(node_id: str) -> NodeModel | None:
        return NodeModel.query.get(node_id)

    @staticmethod
    def select_node_type_for_gpus(gpus_needed: int) -> str:
        if gpus_needed == 1:
            return "gpu-s"
        if gpus_needed <= 4:
            return "gpu-m"
        return "gpu-l"

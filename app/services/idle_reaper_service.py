from app.db import db
from app.models.job_model import SimulationStateModel
from app.models.node_model import NodeModel
from app.provider.fake_provider import provider
from app.utils.clock import clock


class IdleReaperService:
    @staticmethod
    def reap_idle_nodes() -> list[str]:
        now = clock.get_current_time()
        sim_state = db.session.get(SimulationStateModel, 1)
        timeout_minutes = sim_state.idle_timeout_minutes if sim_state else 5.0

        ready_idle_nodes = NodeModel.query.filter(
            NodeModel.status == "ready",
            NodeModel.idle_since.isnot(None),
        ).all()

        terminated_ids = []
        for node in ready_idle_nodes:
            idle_minutes = (now - node.idle_since).total_seconds() / 60.0
            if idle_minutes >= timeout_minutes:
                provider.terminate_node(node.node_id)
                terminated_ids.append(node.node_id)
        return terminated_ids

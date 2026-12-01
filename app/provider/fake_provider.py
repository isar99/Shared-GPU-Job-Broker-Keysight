import datetime
import random
import uuid
from app.const import MAX_ALIVE_NODES, NODE_SPECS
from app.db import db
from app.models.job_model import SimulationStateModel
from app.models.node_model import NodeModel
from app.utils.clock import clock


class CapacityUnavailableError(Exception):
    pass


class MaxNodesExceededError(Exception):
    pass


class FakeCloudProvider:
    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed)

    def alive_node_count(self) -> int:
        return NodeModel.query.filter(NodeModel.status.in_(["provisioning", "ready"])).count()

    def launch_node(self, node_type: str) -> NodeModel:
        if node_type not in NODE_SPECS:
            raise ValueError(f"Unknown node type: {node_type}")

        now = clock.get_current_time()
        sim_state = db.session.get(SimulationStateModel, 1)

        if sim_state and sim_state.capacity_outage_until and now < sim_state.capacity_outage_until:
            raise CapacityUnavailableError("Provider capacity outage active")

        if self.alive_node_count() >= MAX_ALIVE_NODES:
            raise MaxNodesExceededError(f"Max {MAX_ALIVE_NODES} alive nodes reached")

        # ~4% chance to trigger a burst capacity outage lasting 10-20 minutes
        if self.rng.random() < 0.04:
            if sim_state:
                sim_state.capacity_outage_until = now + datetime.timedelta(minutes=self.rng.uniform(10.0, 20.0))
                db.session.commit()
            raise CapacityUnavailableError("Provider capacity burst failure")

        spec = NODE_SPECS[node_type]
        will_fail = self.rng.random() < 0.03
        boot_minutes = 15.0 if will_fail else self.rng.uniform(4.0, 8.0)

        node = NodeModel(
            node_id=f"node-{uuid.uuid4().hex[:8]}",
            node_type=node_type,
            total_gpus=spec["gpus"],
            hourly_rate=spec["hourly_rate"],
            status="provisioning",
            launched_at=now,
            boot_duration_minutes=boot_minutes,
            will_fail_boot=will_fail,
        )
        db.session.add(node)
        db.session.commit()
        return node

    def terminate_node(self, node_id: str) -> None:
        node = db.session.get(NodeModel, node_id)
        if node and node.status in ("provisioning", "ready"):
            node.status = "terminated"
            node.terminated_at = clock.get_current_time()
            node.idle_since = None
            db.session.commit()

    def poll_nodes(self) -> None:
        now = clock.get_current_time()
        provisioning = NodeModel.query.filter_by(status="provisioning").all()

        for node in provisioning:
            elapsed_min = (now - node.launched_at).total_seconds() / 60.0
            if elapsed_min >= node.boot_duration_minutes:
                if node.will_fail_boot:
                    node.status = "failed"
                    node.terminated_at = now
                else:
                    node.status = "ready"
                    node.ready_at = now
                    node.idle_since = now
        db.session.commit()


provider = FakeCloudProvider()

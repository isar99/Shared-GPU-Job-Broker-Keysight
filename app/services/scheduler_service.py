from app.const import PRIORITY_WEIGHTS
from app.db import db
from app.models.job_model import JobModel, SimulationStateModel
from app.models.node_model import NodeModel
from app.provider.fake_provider import (
    CapacityUnavailableError,
    MaxNodesExceededError,
    provider,
)
from app.services.idle_reaper_service import IdleReaperService
from app.services.node_service import NodeService
from app.utils.clock import clock


class SchedulerService:
    @staticmethod
    def reconcile() -> None:
        now = clock.get_current_time()
        sim_state = db.session.get(SimulationStateModel, 1)
        policy = sim_state.policy if sim_state else "isolated"

        queued_jobs = JobModel.query.filter_by(status="queued").all()
        running_jobs = JobModel.query.filter_by(status="running").all()

        # Track active GPUs per team for fair ordering
        team_active_gpus: dict[str, int] = {}
        for rj in running_jobs:
            team_active_gpus[rj.team] = team_active_gpus.get(rj.team, 0) + rj.gpus

        sorted_jobs = sorted(
            queued_jobs,
            key=lambda j: (
                PRIORITY_WEIGHTS.get(j.priority, 1),
                team_active_gpus.get(j.team, 0),
                j.submitted_at,
            ),
        )

        for job in sorted_jobs:
            ready_nodes = (
                NodeModel.query.filter_by(status="ready")
                .order_by(NodeModel.total_gpus.asc(), NodeModel.launched_at.asc())
                .all()
            )

            placed = False
            for node in ready_nodes:
                if policy == "isolated" and node.assigned_team not in (None, job.team):
                    continue
                if node.free_gpus >= job.gpus:
                    job.status = "running"
                    job.node_id = node.node_id
                    job.started_at = now
                    node.idle_since = None
                    if policy == "isolated":
                        node.assigned_team = job.team
                    team_active_gpus[job.team] = team_active_gpus.get(job.team, 0) + job.gpus
                    db.session.commit()
                    placed = True
                    break

            if not placed:
                provisioning_nodes = NodeModel.query.filter_by(status="provisioning").all()
                already_booting = any(
                    p.total_gpus >= job.gpus
                    and (policy == "bin_packed" or p.assigned_team in (None, job.team))
                    for p in provisioning_nodes
                )
                if not already_booting:
                    node_type = NodeService.select_node_type_for_gpus(job.gpus)
                    try:
                        new_node = provider.launch_node(node_type)
                        if policy == "isolated":
                            new_node.assigned_team = job.team
                            db.session.commit()
                    except (CapacityUnavailableError, MaxNodesExceededError):
                        pass

        IdleReaperService.reap_idle_nodes()

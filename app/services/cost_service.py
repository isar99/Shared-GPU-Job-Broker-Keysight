import datetime
from app.const import MIN_BILLING_SECONDS
from app.models.job_model import JobModel
from app.models.node_model import NodeModel
from app.utils.clock import clock


class CostService:
    @staticmethod
    @staticmethod
    def generate_report(
            start_time: datetime.datetime | None = None,
            end_time: datetime.datetime | None = None,
        ) -> dict:
        now = clock.get_current_time()
        if start_time and start_time.tzinfo is not None:
            start_time = start_time.replace(tzinfo=None)
        if end_time and end_time.tzinfo is not None:
            end_time = end_time.replace(tzinfo=None)

        w_end = end_time or now

        nodes = NodeModel.query.all()
        if start_time is None:
            w_start = min((n.launched_at for n in nodes), default=now)
        else:
            w_start = start_time

        # 1. Total cluster cost (per-second with 10-minute minimum charge per node)
        total_cluster_cost = 0.0
        for node in nodes:
            n_start = node.launched_at
            n_end = node.terminated_at or now
            billed_end = max(n_end, n_start + datetime.timedelta(seconds=MIN_BILLING_SECONDS))

            overlap_start = max(n_start, w_start)
            overlap_end = min(billed_end, w_end)
            if overlap_end > overlap_start:
                hours = (overlap_end - overlap_start).total_seconds() / 3600.0
                total_cluster_cost += hours * node.hourly_rate

        # 2. Direct team GPU-hours & direct cost
        started_jobs = JobModel.query.filter(JobModel.started_at.isnot(None)).all()
        team_gpu_hours: dict[str, float] = {}
        team_direct_cost: dict[str, float] = {}

        for job in started_jobs:
            if not job.node:
                continue
            j_start = job.started_at
            j_end = job.ended_at or now
            overlap_start = max(j_start, w_start)
            overlap_end = min(j_end, w_end)
            if overlap_end >= overlap_start:
                hours = (overlap_end - overlap_start).total_seconds() / 3600.0
                gpu_hrs = hours * job.gpus
                per_gpu_rate = job.node.hourly_rate / job.node.total_gpus
                cost = gpu_hrs * per_gpu_rate

                team_gpu_hours[job.team] = team_gpu_hours.get(job.team,
                                                              0.0) + gpu_hrs
                team_direct_cost[job.team] = team_direct_cost.get(job.team,
                                                                  0.0) + cost
        # 3. Proportional idle cost attribution
        total_direct = sum(team_direct_cost.values())
        total_idle_cost = max(0.0, total_cluster_cost - total_direct)
        total_gpu_hours = sum(team_gpu_hours.values())

        teams_summary = []
        for team in sorted(team_gpu_hours.keys()):
            gh = team_gpu_hours[team]
            dc = team_direct_cost[team]
            idle_share = (gh / total_gpu_hours * total_idle_cost) if total_gpu_hours > 0 else 0.0
            teams_summary.append(
                {
                    "team": team,
                    "gpu_hours": round(gh, 4),
                    "direct_cost": round(dc, 4),
                    "attributed_idle_cost": round(idle_share, 4),
                    "total_cost": round(dc + idle_share, 4),
                }
            )

        return {
            "window_start": w_start,
            "window_end": w_end,
            "total_cluster_cost": round(total_cluster_cost, 4),
            "total_idle_cost": round(total_idle_cost, 4),
            "teams": teams_summary,
        }

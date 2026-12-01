import uuid
from app.db import db
from app.models.job_model import JobModel
from app.models.node_model import NodeModel
from app.services.scheduler_service import SchedulerService
from app.utils.clock import clock


class JobService:
    @staticmethod
    def submit_job(data: dict) -> JobModel:
        existing = JobModel.query.filter_by(client_key=data["client_key"]).first()
        if existing:
            return existing

        now = clock.get_current_time()
        job = JobModel(
            job_id=f"job-{uuid.uuid4().hex[:8]}",
            client_key=data["client_key"],
            team=data["team"],
            gpus=data["gpus"],
            estimated_minutes=data["estimated_minutes"],
            priority=data.get("priority", "normal"),
            status="queued",
            submitted_at=now,
        )
        db.session.add(job)
        db.session.commit()

        SchedulerService.reconcile()
        return job

    @staticmethod
    def get_job(job_id: str) -> JobModel | None:
        return db.session.get(JobModel, job_id)

    @staticmethod
    def list_jobs(status: str | None = None) -> list[JobModel]:
        query = JobModel.query
        if status:
            query = query.filter_by(status=status)
        return query.order_by(JobModel.submitted_at.asc()).all()

    @staticmethod
    def _release_node_if_empty(node_id: str) -> None:
        node = db.session.get(NodeModel, node_id)
        if not node:
            return
        active_count = JobModel.query.filter_by(node_id=node_id, status="running").count()
        if active_count == 0:
            node.idle_since = clock.get_current_time()
            node.assigned_team = None
            db.session.commit()

    @staticmethod
    def cancel_job(job_id: str) -> JobModel:
        job = db.session.get(JobModel, job_id)
        if not job:
            raise LookupError(f"Job {job_id} not found")
        if job.status in ("succeeded", "failed", "cancelled"):
            return job

        job.status = "cancelled"
        job.ended_at = clock.get_current_time()
        db.session.commit()

        if job.node_id:
            JobService._release_node_if_empty(job.node_id)

        SchedulerService.reconcile()
        return job

    @staticmethod
    def complete_job(job_id: str, final_status: str = "succeeded") -> JobModel:
        job = db.session.get(JobModel, job_id)
        if not job:
            raise LookupError(f"Job {job_id} not found")
        if job.status != "running":
            raise ValueError(f"Cannot complete job in status '{job.status}'")

        job.status = final_status
        job.ended_at = clock.get_current_time()
        db.session.commit()

        if job.node_id:
            JobService._release_node_if_empty(job.node_id)

        SchedulerService.reconcile()
        return job

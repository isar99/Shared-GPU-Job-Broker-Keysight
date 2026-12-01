from flask.views import MethodView
from flask_smorest import Blueprint, abort
from app.schemas.broker_schema import (
    JobCompleteSchema,
    JobQuerySchema,
    JobSchema,
    JobSubmitSchema,
)
from app.services.job_service import JobService

blp = Blueprint("jobs", "jobs", url_prefix="/jobs", description="GPU job submission and lifecycle")


@blp.route("")
class JobCollection(MethodView):
    @blp.arguments(JobQuerySchema, location="query")
    @blp.response(200, JobSchema(many=True))
    def get(self, query_args):
        return JobService.list_jobs(status=query_args.get("status"))

    @blp.arguments(JobSubmitSchema)
    @blp.response(201, JobSchema)
    def post(self, payload):
        return JobService.submit_job(payload)


@blp.route("/<string:job_id>")
class JobResource(MethodView):
    @blp.response(200, JobSchema)
    def get(self, job_id):
        job = JobService.get_job(job_id)
        if not job:
            abort(404, message=f"Job {job_id} not found")
        return job


@blp.route("/<string:job_id>/cancel")
class JobCancelResource(MethodView):
    @blp.response(200, JobSchema)
    def post(self, job_id):
        try:
            return JobService.cancel_job(job_id)
        except LookupError as exc:
            abort(404, message=str(exc))


@blp.route("/<string:job_id>/complete")
class JobCompleteResource(MethodView):
    @blp.arguments(JobCompleteSchema)
    @blp.response(200, JobSchema)
    def post(self, payload, job_id):
        try:
            return JobService.complete_job(job_id, final_status=payload["status"])
        except LookupError as exc:
            abort(404, message=str(exc))
        except ValueError as exc:
            abort(400, message=str(exc))

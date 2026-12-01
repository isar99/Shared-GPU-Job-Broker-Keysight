from flask.views import MethodView
from flask_smorest import Blueprint
from ..schemas.job_schema import JobSchema
from ..models.job_model import JobModel
from ..services.job_manager import JobManager

blp = Blueprint("Job", "job", description="operations in job")

@blp.route("/job")
class Job(MethodView):
    @blp.arguments(JobSchema)
    @blp.response(201, JobSchema)
    def post(self, job_data):

        # job = JobManager.create_job(job_data)
        return job_data


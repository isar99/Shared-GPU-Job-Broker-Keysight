from flask.views import MethodView
from flask_smorest import Blueprint
from app.schemas.broker_schema import CostQuerySchema, CostReportSchema
from app.services.cost_service import CostService

blp = Blueprint("reports", "reports", url_prefix="/reports", description="Cost and GPU-hour attribution")


@blp.route("/costs")
class CostReportResource(MethodView):
    @blp.arguments(CostQuerySchema, location="query")
    @blp.response(200, CostReportSchema)
    def get(self, query_args):
        return CostService.generate_report(
            start_time=query_args.get("start_time"),
            end_time=query_args.get("end_time"),
        )

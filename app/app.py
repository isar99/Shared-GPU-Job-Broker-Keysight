import os
from flask import Flask
from flask_smorest import Api
from app.api.jobs import blp as JobsBlueprint
from app.api.nodes import blp as NodesBlueprint
from app.api.reports import blp as ReportsBlueprint
from app.const import DEFAULT_IDLE_TIMEOUT_MINUTES
from app.db import db
from app.models.job_model import SimulationStateModel
from app.utils.clock import clock


def create_app(db_uri: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config["API_TITLE"] = "Northwind Shared GPU Job Broker"
    app.config["API_VERSION"] = "v1"
    app.config["OPENAPI_VERSION"] = "3.0.3"
    app.config["OPENAPI_URL_PREFIX"] = "/"
    app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui"
    app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"

    app.config["SQLALCHEMY_DATABASE_URI"] = db_uri or os.getenv("DATABASE_URL", "sqlite:///broker.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    api = Api(app)

    api.register_blueprint(JobsBlueprint)
    api.register_blueprint(NodesBlueprint)
    api.register_blueprint(ReportsBlueprint)

    @app.get("/healthz")
    def healthz():
        return {"status": "ok", "current_time": clock.get_current_time().isoformat()}

    with app.app_context():
        db.create_all()
        sim_state = db.session.get(SimulationStateModel, 1)
        if sim_state is None:
            sim_state = SimulationStateModel(
                id=1,
                current_time=clock.get_current_time(),
                policy=os.getenv("BROKER_POLICY", "isolated"),
                idle_timeout_minutes=float(os.getenv("IDLE_TIMEOUT_MINUTES", DEFAULT_IDLE_TIMEOUT_MINUTES)),
            )
            db.session.add(sim_state)
            db.session.commit()
        else:
            clock.set_time(sim_state.current_time)

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=5000, debug=True)

# python -m venv keysight_venv
# source keysight_venv/bin/activate
# pip install -r requirements.txt
# flask --app app.app:create_app run --port 5000

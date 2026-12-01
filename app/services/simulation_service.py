from app.db import db
from app.models.job_model import SimulationStateModel
from app.provider.fake_provider import provider
from app.services.scheduler_service import SchedulerService
from app.utils.clock import clock


class SimulationService:
    @staticmethod
    def advance_time(minutes: float) -> dict:
        clock.advance(minutes)
        now = clock.get_current_time()

        sim_state = db.session.get(SimulationStateModel, 1)
        if sim_state:
            sim_state.current_time = now
            db.session.commit()

        provider.poll_nodes()
        SchedulerService.reconcile()

        return {"current_time": now.isoformat()}

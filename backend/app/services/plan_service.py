import json

from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..core.redis_client import get_redis
from ..repositories.plan_repository import PlanRepository
from ..repositories.user_repository import UserRepository
from ..repositories.task_repository import TaskRepository
from ..schemas.study_plan import StudyPlanCreate, StudyPlanRead, StudyPlanUpdate, PlanMetrics

_METRICS_TTL = 120

class PlanService:
    def __init__(self, db: Session) -> None:
        self.repo = PlanRepository(db)
        self.user_repo = UserRepository(db)
        self.task_repo = TaskRepository(db)

    def create_plan(self, data: StudyPlanCreate) -> StudyPlanRead:
        if not self.user_repo.get_by_id(data.user_id):
            raise HTTPException(status_code=404, detail="User not found")
        plan = self.repo.create(data)
        return StudyPlanRead.model_validate(plan)

    def get_plan(self, plan_id: int) -> StudyPlanRead:
        plan = self.repo.get_by_id(plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail="Plan not found")
        return StudyPlanRead.model_validate(plan)

    def get_plans_by_user(self, user_id: int) -> list[StudyPlanRead]:
        if not self.user_repo.get_by_id(user_id):
            raise HTTPException(status_code=404, detail="User not found")
        plans = self.repo.get_by_user_id(user_id)
        return [StudyPlanRead.model_validate(p) for p in plans]

    def update_plan(self, plan_id: int, data: StudyPlanUpdate) -> StudyPlanRead:
        plan = self.repo.update(plan_id, data)
        if not plan:
            raise HTTPException(status_code=404, detail="Plan not found")
        return StudyPlanRead.model_validate(plan)

    def get_plan_metrics(self, plan_id: int) -> PlanMetrics:
        if not self.repo.get_by_id(plan_id):
            raise HTTPException(status_code=404, detail="Plan not found")

        cache_key = f"plan:{plan_id}:metrics"
        r = get_redis()

        if r:
            try:
                cached = r.get(cache_key)
                if cached:
                    return PlanMetrics(**json.loads(cached))
            except Exception:
                pass

        raw = self.task_repo.get_metrics_by_plan_id(plan_id)
        metrics = PlanMetrics(**raw)

        if r:
            try:
                r.setex(cache_key, _METRICS_TTL, json.dumps(raw))
            except Exception:
                pass
        return metrics

import math
from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..repositories.plan_repository import PlanRepository
from ..repositories.user_repository import UserRepository
from ..repositories.task_repository import TaskRepository
from ..schemas.study_plan import (
    StudyPlanCreate,
    StudyPlanRead,
    StudyPlanUpdate,
    PlanMetrics,
    TaskRebalanceSuggestion,
    RebalanceSpreadOverWeeks,
    RebalanceSuggestions,
    PlanRebalanceResponse,
)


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

        raw = self.task_repo.get_metrics_by_plan_id(plan_id)
        return PlanMetrics(**raw)

    def get_rebalance_suggestion(self, plan_id: int) -> PlanRebalanceResponse:
        plan = self.repo.get_by_id(plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail="Plan not found")

        tasks = self.task_repo.get_by_plan_id(plan_id)
        pending = [t for t in tasks if not t.completed]

        if not pending:
            return PlanRebalanceResponse(status="no_pending_tasks")

        if plan.hours_per_week <= 0:
            return PlanRebalanceResponse(status="no_weekly_budget")

        total_pending = sum(t.estimated_hours for t in pending)
        hpw = plan.hours_per_week
        weeks_needed = math.ceil(total_pending / hpw)

        if total_pending <= hpw:
            return PlanRebalanceResponse(
                status="balanced",
                total_pending_hours=round(total_pending, 1),
                hours_per_week=hpw,
                weeks_needed=weeks_needed,
            )

        factor = hpw / total_pending

        reduce_suggestions = [
            TaskRebalanceSuggestion(
                task_id=t.id,
                title=t.title,
                current_hours=t.estimated_hours,
                suggested_hours=round(t.estimated_hours * factor, 1),
            )
            for t in pending
        ]

        spread = RebalanceSpreadOverWeeks(
            weeks_needed=weeks_needed,
            hours_per_week=hpw,
            excess_hours=round(total_pending - hpw, 1),
        )

        return PlanRebalanceResponse(
            status="overloaded",
            total_pending_hours=round(total_pending, 1),
            hours_per_week=hpw,
            weeks_needed=weeks_needed,
            suggestions=RebalanceSuggestions(
                reduce_per_task=reduce_suggestions,
                spread_over_weeks=spread,
            ),
        )

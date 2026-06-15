from datetime import date

from typing import Literal
from pydantic import BaseModel


class StudyPlanCreate(BaseModel):
    user_id: int
    goal: str
    hours_per_week: float
    description: str | None = None
    target_date: date | None = None


class StudyPlanRead(BaseModel):
    id: int
    user_id: int
    goal: str
    hours_per_week: float
    description: str | None = None
    target_date: date | None = None

    model_config = {"from_attributes": True}


class StudyPlanUpdate(BaseModel):
    description: str | None = None
    target_date: date | None = None

class PlanMetrics(BaseModel):
    total_tasks: int
    completed_tasks: int
    completion_percentage: float
    total_estimated_hours: float
    completed_hours: float

class TaskRebalanceSuggestion(BaseModel):
    task_id: int
    title: str
    current_hours: float
    suggested_hours: float


class RebalanceSpreadOverWeeks(BaseModel):
    weeks_needed: int
    hours_per_week: float
    excess_hours: float


class RebalanceSuggestions(BaseModel):
    reduce_per_task: list[TaskRebalanceSuggestion]
    spread_over_weeks: RebalanceSpreadOverWeeks


class PlanRebalanceResponse(BaseModel):
    status: Literal["balanced", "overloaded", "no_pending_tasks", "no_weekly_budget"]
    total_pending_hours: float | None = None
    hours_per_week: float | None = None
    weeks_needed: int | None = None
    suggestions: RebalanceSuggestions | None = None

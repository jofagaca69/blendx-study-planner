from sqlalchemy.orm import Session
from sqlalchemy import func, case

from ..models.study_task import StudyTask
from ..schemas.study_task import StudyTaskCreate, StudyTaskUpdate


class TaskRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, plan_id: int, data: StudyTaskCreate) -> StudyTask:
        task = StudyTask(plan_id=plan_id, **data.model_dump())
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_by_id(self, task_id: int) -> StudyTask | None:
        return self.db.query(StudyTask).filter(StudyTask.id == task_id).first()

    def get_by_plan_id(self, plan_id: int) -> list[StudyTask]:
        return self.db.query(StudyTask).filter(StudyTask.plan_id == plan_id).all()

    def update(self, task_id: int, data: StudyTaskUpdate) -> StudyTask | None:
        task = self.get_by_id(task_id)
        if not task:
            return None
        for field, value in data.model_dump().items():
            setattr(task, field, value)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_metrics_by_plan_id(self, plan_id: int) -> dict:
        row = (
        self.db.query(
            func.count(StudyTask.id).label("total_tasks"),
            func.sum(
                case((StudyTask.completed == True, 1), else_=0)
            ).label("completed_tasks"),
            func.coalesce(
                func.sum(StudyTask.estimated_hours), 0.0
            ).label("total_estimated_hours"),
            func.coalesce(
                func.sum(
                    case(
                        (StudyTask.completed == True, StudyTask.estimated_hours),
                        else_=0.0,
                    )
                ),
                0.0,
            ).label("completed_hours"),
        )
        .filter(StudyTask.plan_id == plan_id)
        .one()
    )
        total = row.total_tasks or 0
        completed = row.completed_tasks or 0
        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "completion_percentage": round(completed / total * 100, 1) if total > 0 else 0.0,
            "total_estimated_hours": float(row.total_estimated_hours),
            "completed_hours": float(row.completed_hours),
        }

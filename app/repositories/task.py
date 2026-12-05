from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.task import Task

class TaskRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, task_id: int):
        stmt = select(Task).where(Task.id == task_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self, limit: int = 20, offset: int = 0):
        stmt = select(Task).order_by(Task.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_project(self, project_id: int, limit: int = 20, offset: int = 0):
        stmt = select(Task).where(Task.project_id == project_id).order_by(Task.created_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_assignee(self, user_id: int, limit: int = 20, offset: int = 0):
        from app.models.taskAssignee import TaskAssignee
        stmt = (
            select(Task).join(TaskAssignee, Task.id == TaskAssignee.task_id)
            .where(TaskAssignee.user_id == user_id)
            .order_by(Task.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_status(self, status: str, limit: int = 20, offset: int = 0):
        stmt = (
            select(Task)
            .where(Task.status == status)
            .order_by(Task.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self,
                     project_id: int,
                     created_by_id: int,
                     title: str,
                     description: str,
                     status: str = 'todo',
                     priority: str = 'medium',
                     due_date: datetime | None = None
                     ):
        task = Task(
            project_id=project_id,
            created_by_id=created_by_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date=due_date
        )
        self.session.add(task)
        await self.session.flush()
        await self.session.refresh(task)
        return task

    async def update(self, task: Task, **kwargs):
        allowed_fields = {
            "title",
            "description",
            "status",
            "priority",
            "due_date",
        }
        for field, value in kwargs.items():
            if field in allowed_fields:
                setattr(task, field, value)
        await self.session.flush()
        await self.session.refresh(task)
        return task

    async def delete(self, task: Task):
        await self.session.delete(task)
        await self.session.flush()
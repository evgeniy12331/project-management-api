from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.taskAssignee import TaskAssignee

class TaskAssigneeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, assignment_id: int):
        stmt = select(TaskAssignee).where(TaskAssignee.id == assignment_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_task_and_user(self, task_id: int, user_id: int):
        stmt = select(TaskAssignee.task_id == task_id, TaskAssignee.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_task(self, task_id: int, limit: int = 20, offset: int = 0):
        stmt = (
            select(TaskAssignee).where(TaskAssignee.task_id == task_id)
            .order_by(TaskAssignee.assigned_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_user(self, user_id: int, limit: int = 20, offset: int = 0):
        stmt = (
            select(TaskAssignee.user_id == user_id)
            .order_by(TaskAssignee.assigned_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, task_id: int, user_id: int):
        assignment = TaskAssignee(task_id=task_id, user_id=user_id)
        self.session.add(assignment)
        await self.session.flush()
        await self.session.refresh(assignment)
        return assignment

    async def delete(self, assignment: TaskAssignee):
        await self.session.delete(assignment)
        await self.session.flush()
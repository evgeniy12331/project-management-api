from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.subtask import Subtask

class SubTaskRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, subtask_id: int):
        stmt = select(Subtask).where(Subtask.id == subtask_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_task(self, task_id: int, limit: int = 0, offset: int = 0):
        stmt = (
            select(Subtask).where(Subtask.task_id == task_id)
            .order_by(Subtask.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_status(self, status: str, limit: int = 20, offset: int = 0):
        stmt = (
            select(Subtask).where(Subtask.status == status)
            .order_by(Subtask.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, task_id: int, title: str, description: str | None = None, status: str = 'todo'):
        subtask = Subtask(
                task_id=task_id,
                title=title,
                description=description,
                status=status
        )
        self.session.add(subtask)
        await self.session.flush()
        await self.session.refresh(subtask)
        return subtask

    async def update(self, subtask: Subtask, title: str | None = None, description: str | None = None, status: str | None = None):
        if title is not None:
            subtask.title=title
        if description is not None:
            subtask.description=description
        if status is not None:
            subtask.status=status
        await self.session.flush()
        await self.session.refresh(subtask)
        return subtask

    async def delete(self, subtask: Subtask):
        await self.session.delete(subtask)
        await self.session.flush()

from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.subtask import SubTaskRepository
from app.repositories.task import TaskRepository
from app.core.exceptions import NotFoundException

class SubtaskService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.subtask_repo = SubtaskService(session)
        self.task_repo = TaskRepository(session)

    async def create_subtask(self, task_id: int, title: str, description: str):
        task = await self.task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundException()
        try:
            subtask = await self.subtask_repo.create_subtask(task_id=task_id,title=title, description=description)
            await self.session.commit()
            return subtask
        except Exception:
            await self.session.rollback()
            raise

    async def get_subtask(self, subtask_id: int):
        subtask = await self.subtask_repo.get_subtask(subtask_id)
        if not subtask:
            raise NotFoundException()
        return subtask

    async def get_task_subtasks(self, task_id: int, limit: int = 20, offset: int = 0):
        task = self.task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundException()
        return await self.subtask_repo.get_task_subtasks(task_id=task_id,limit=limit,offset=offset)

    async def get_subtask_by_status(self, status: str, limit: int = 20, offset: int = 0):
        return await self.subtask_repo.get_subtask_by_status(status=status,limit=limit,offset=offset)

    async def update_subtask(self, subtask_id: int, title: str | None, description: str | None, status: str | None):
        subtask = await self.subtask_repo.get_subtask(subtask_id)
        if not subtask:
            raise NotFoundException()
        try:
            updated_subtask = await self.subtask_repo.update_subtask(subtask_id=subtask_id,title=title,description=description,status=status)
            await self.session.commit()
            return updated_subtask
        except Exception:
            await self.session.rollback()
            raise

    async def delete_subtask(self, subtask_id: int):
        subtask = await self.subtask_repo.get_subtask(subtask_id)
        if not subtask:
            raise NotFoundException()
        try:
            await self.subtask_repo.delete_subtask(subtask)
            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise
        















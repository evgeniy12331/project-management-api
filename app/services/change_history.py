from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.change_history import ChangeHistoryRepository
from app.repositories.task import TaskRepository
from app.core.exceptions import NotFoundException

class ChangeHistoryService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.history_repo = ChangeHistoryRepository(session)
        self.task_repo = TaskRepository(session)

    async def create_history(
        self,
        task_id: int,
        changed_by_id: int,
        field_name: str,
        old_value: str | None,
        new_value: str | None,
    ):
        task = await self.task_repo.get_by_id(task_id)

        if not task:
            raise NotFoundException("Task not found")

        try:
            history = await self.history_repo.create(
                task_id=task_id,
                changed_by_id=changed_by_id,
                field_name=field_name,
                old_value=old_value,
                new_value=new_value,
            )
            await self.session.commit()
            return history

        except Exception:
            await self.session.rollback()
            raise

    async def get_history(self, history_id: int):
        history = await self.history_repo.get_by_id(history_id)

        if not history:
            raise NotFoundException("Change history not found")

        return history

    async def get_task_history(
        self,
        task_id: int,
        limit: int = 20,
        offset: int = 0,
    ):
        task = await self.task_repo.get_by_id(task_id)

        if not task:
            raise NotFoundException("Task not found")

        return await self.history_repo.get_by_task(
            task_id=task_id,
            limit=limit,
            offset=offset,
        )
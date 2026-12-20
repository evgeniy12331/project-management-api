
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.subtask import SubTaskRepository
from app.repositories.task import TaskRepository
from app.core.exceptions import NotFoundException

class SubtaskService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.subtask_repo = SubTaskRepository(session)
        self.task_repo = TaskRepository(session)

    async def create_subtask(
        self,
        task_id: int,
        title: str,
        description: str | None = None,
    ):
        task = await self.task_repo.get_by_id(task_id)

        if not task:
            raise NotFoundException("Task not found")

        try:
            subtask = await self.subtask_repo.create(
                task_id=task_id,
                title=title,
                description=description,
            )

            await self.session.commit()

            return subtask

        except Exception:
            await self.session.rollback()
            raise

    async def get_subtask(self, subtask_id: int):
        subtask = await self.subtask_repo.get_by_id(subtask_id)

        if not subtask:
            raise NotFoundException("Subtask not found")

        return subtask

    async def get_task_subtasks(
        self,
        task_id: int,
        limit: int = 20,
        offset: int = 0,
    ):
        task = await self.task_repo.get_by_id(task_id)

        if not task:
            raise NotFoundException("Task not found")

        return await self.subtask_repo.get_by_task(
            task_id=task_id,
            limit=limit,
            offset=offset,
        )

    async def get_subtask_by_status(
        self,
        status: str,
        limit: int = 20,
        offset: int = 0,
    ):
        return await self.subtask_repo.get_status(
            status=status,
            limit=limit,
            offset=offset,
        )

    async def update_subtask(
        self,
        subtask_id: int,
        title: str | None = None,
        description: str | None = None,
        status: str | None = None,
    ):
        subtask = await self.subtask_repo.get_by_id(subtask_id)

        if not subtask:
            raise NotFoundException("Subtask not found")

        update_data = {}

        if title is not None:
            update_data["title"] = title

        if description is not None:
            update_data["description"] = description

        if status is not None:
            update_data["status"] = status

        if not update_data:
            return subtask

        try:
            updated_subtask = await self.subtask_repo.update(
                subtask_id=subtask_id,
                **update_data,
            )

            await self.session.commit()

            return updated_subtask

        except Exception:
            await self.session.rollback()
            raise

    async def delete_subtask(self, subtask_id: int):
        subtask = await self.subtask_repo.get_by_id(subtask_id)

        if not subtask:
            raise NotFoundException("Subtask not found")

        try:
            await self.subtask_repo.delete(subtask)

            await self.session.commit()

        except Exception:
            await self.session.rollback()
            raise
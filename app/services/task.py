
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException, ForbiddenException
from app.models.task import Task
from app.repositories.project import ProjectRepository
from app.repositories.task import TaskRepository

class TaskService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.task_repo = TaskRepository(session)
        self.project_repo = ProjectRepository(session)

    async def _get_owned_project(self, project_id: int, user_id: int):
        project = await self.project_repo.get_by_id(project_id)

        if project is None:
            raise NotFoundException("Project not found")

        if project.owner_id != user_id:
            raise ForbiddenException("You do not have access to this project")

        return project

    async def _get_task_or_404(self, task_id: int) -> Task:
        task = await self.task_repo.get_by_id(task_id)

        if task is None:
            raise NotFoundException("Task not found")

        return task

    async def get_task(self, task_id: int, user_id: int) -> Task:
        task = await self._get_task_or_404(task_id)

        await self._get_owned_project(task.project_id, user_id)

        return task

    async def get_project_tasks(
        self,
        project_id: int,
        user_id: int,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Task]:
        await self._get_owned_project(project_id, user_id)

        return await self.task_repo.get_by_project(
            project_id=project_id,
            limit=limit,
            offset=offset,
        )

    async def create(
        self,
        project_id: int,
        user_id: int,
        title: str,
        description: str | None = None,
        status: str = "todo",
        priority: str = "medium",
        due_date: datetime | None = None,
    ) -> Task:
        await self._get_owned_project(project_id, user_id)

        task = await self.task_repo.create(
            project_id=project_id,
            created_by_id=user_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date=due_date,
        )

        await self.session.commit()

        return task

    async def update_task(
        self,
        task_id: int,
        user_id: int,
        title: str | None = None,
        description: str | None = None,
        status: str | None = None,
        priority: str | None = None,
        due_date: datetime | None = None,
    ) -> Task:
        task = await self._get_task_or_404(task_id)

        await self._get_owned_project(task.project_id, user_id)

        update_data = {
            key: value
            for key, value in {
                "title": title,
                "description": description,
                "status": status,
                "priority": priority,
                "due_date": due_date,
            }.items()
            if value is not None
        }

        if update_data:
            task = await self.task_repo.update(task, **update_data)

            await self.session.commit()

        return task

    async def delete_task(self, task_id: int, user_id: int) -> None:
        task = await self._get_task_or_404(task_id)

        await self._get_owned_project(task.project_id, user_id)

        await self.task_repo.delete(task)

        await self.session.commit()
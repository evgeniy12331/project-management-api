from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenException, NotFoundException
from app.models.project import Project
from app.repositories.project import ProjectRepository


class ProjectService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.project_repo = ProjectRepository(session)

    async def get_project(self, project_id: int) -> Project:
        project = await self.project_repo.get_by_id(project_id)
        if project is None:
            raise NotFoundException("Project not found")
        return project

    async def get_user_projects(
        self,
        owner_id: int,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Project]:
        return await self.project_repo.get_by_owner(
            owner_id=owner_id,
            limit=limit,
            offset=offset,
        )

    async def create_project(
        self,
        owner_id: int,
        name: str,
        description: str | None = None,
    ) -> Project:
        project = await self.project_repo.create(
            owner_id=owner_id,
            name=name,
            description=description,
        )
        await self.session.commit()
        return project

    async def update_project(
        self,
        project_id: int,
        user_id: int,
        name: str | None = None,
        description: str | None = None,
    ) -> Project:
        project = await self.get_project(project_id)
        if project.owner_id != user_id:
            raise ForbiddenException("Not enough permissions to update this project")

        update_data: dict[str, object] = {}
        if name is not None:
            update_data["name"] = name
        if description is not None:
            update_data["description"] = description

        if update_data:
            project = await self.project_repo.update(project, **update_data)
            await self.session.commit()

        return project

    async def delete_project(self, project_id: int, user_id: int) -> None:
        project = await self.get_project(project_id)
        if project.owner_id != user_id:
            raise ForbiddenException("Not enough permissions to delete this project")

        await self.project_repo.delete(project)
        await self.session.commit()
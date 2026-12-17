from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import NotFoundException, ForbiddenException, ConflictException
from app.repositories.project import ProjectRepository
from app.repositories.project_member import ProjectMemberRepository
from app.repositories.user import UserRepository

class ProjectMemberService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.project_repo = ProjectRepository(session)
        self.member_repo = ProjectMemberRepository(session)
        self.user_repo = UserRepository(session)

    async def check_owner(self, project_id: int, user_id: int):
        project = await self.project_repo.get_by_owner(project_id)
        if project is None:
            raise NotFoundException()
        if project.owner_id != user_id:
            raise ForbiddenException()
        return project

    async def check_membership(self, project_id: int, user_id: int):
        project = await self.project_repo.get_by_id(project_id)
        if project is None:
            raise NotFoundException()
        if project.owner_id == user_id:
            return True
        member = await self.member_repo.get_by_project_and_user(project_id, user_id)
        if member is None:
            raise ForbiddenException()
        return True

    async def get_project_members(self, project_id: int, user_id: int, limit: int = 20, offset: int = 0):
        await self.check_membership(project_id, user_id)
        return await self.member_repo.get_by_project(project_id=project_id,limit=limit,offset=offset)
    
    async def get_user_membership(self, user_id: int, limit: int = 20, offset: int = 0):
        return await self.member_repo.get_by_user(user_id=user_id, limit=limit, offset=offset)

    async def add_member(self, project_id: int, owner_id: int, user_id: int, role: str = 'member'):
        await self.check_owner(project_id, owner_id)
        user = await self.user_repo.get_by_id(user_id)
        if user is None:
            raise NotFoundException()
        existing_member = await self.member_repo.get_by_project_and_user(project_id=project_id, user_id=user_id)
        if existing_member is not None:
            raise ConflictException()
        if role not in {'member','manager'}:
            raise ConflictException()
        member = await self.member_repo.create(project_id=project_id, user_id=user_id, role=role)
        await self.session.commit()
        return member

    async def remove_member(self, project_id: int, owner_id: int, user_id: int):
        await self.check_owner(project_id, owner_id)
        member = await self.member_repo.get_by_project_and_user(project_id=project_id, user_id=user_id)
        if member is None:
            raise NotFoundException()
        await self.member_repo.delete(member)
        await self.session.commit()











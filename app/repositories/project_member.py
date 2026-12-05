from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.project_member import ProjectMember

class ProjectMemberRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, member_id: int):
        stmt = select(ProjectMember).where(ProjectMember.id == member_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_project_and_user(self, project_id: int, user_id: int):
        stmt = select(ProjectMember).where(ProjectMember.project_id == project_id, ProjectMember.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_project(self, project_id: int, limit: int = 20, offset: int = 0):
        stmt = select(ProjectMember).where(ProjectMember.project_id == project_id).order_by(ProjectMember.joined_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_user(self, user_id: int, limit: int = 20, offset: int = 0):
        stmt = select(ProjectMember).where(ProjectMember.user_id == user_id).order_by(ProjectMember.joined_at.desc()).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, project_id: int, user_id: int, role: str = 'member'):
        member =  ProjectMember(project_id=project_id,user_id=user_id,role=role)
        self.session.add(member)
        await self.session.flush()
        await self.session.refresh(member)
        return member

    async def delete(self, member: ProjectMember):
        await self.session.delete(member)
        await self.session.flush()





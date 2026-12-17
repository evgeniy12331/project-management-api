from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from app.repositories.task_assignee import TaskAssigneeRepository
from app.repositories.user import UserRepository
from app.repositories.task import TaskRepository
from app.core.exceptions import NotFoundException, ConflictException

class TaskAssigneeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.assignee_repo = TaskAssigneeRepository(db)
        self.task_repo = TaskRepository(db)
        self.user_repo = UserRepository(db)

    async def assign_user(self, task_id: int, user_id: int):
        task = await self.task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundException('task not found')
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException('user not found')
        existing = await self.assignee_repo.get_by_task(task_id=task_id, user_id=user_id)
        if existing:
            raise ConflictException()
        try:
            assignee = await self.assignee_repo.create(task_id=task_id, user_id=user_id)
            await self.db.commit()
            return assignee
        except IntegrityError:
            await self.db.rollback()
            raise ConflictException()

    async def remove_assignee(self, task_id: int, user_id: int):
        assignee = await self.assignee_repo.get_task_and_user(task_id=task_id, user_id=user_id)
        if not assignee:
            raise NotFoundException()
        try:
            await self.assignee_repo.delete(assignee)
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

    async def get_task_assignee(self, task_id: int):
        task = await self.task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundException()
        return await self.assignee_repo.get_by_task(task_id)

    async def is_assigned(self, task_id: int, user_id: int):
        assignee = await self.assignee_repo.get_task_and_user(task_id=task_id, user_id=user_id)
        return assignee is not None




























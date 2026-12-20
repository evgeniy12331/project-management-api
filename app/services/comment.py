
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.comment import CommentRepository
from app.repositories.task import TaskRepository
from app.core.exceptions import (
    NotFoundException,
    ForbiddenException,
)


class CommentService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.comment_repo = CommentRepository(session)
        self.task_repo = TaskRepository(session)

    async def create(
        self,
        task_id: int,
        user_id: int,
        content: str,
    ):
        task = await self.task_repo.get_by_id(task_id)

        if task is None:
            raise NotFoundException("Task not found")

        try:
            comment = await self.comment_repo.create(
                task_id=task_id,
                user_id=user_id,
                content=content,
            )

            await self.session.commit()
            await self.session.refresh(comment)

            return comment

        except Exception:
            await self.session.rollback()
            raise

    async def get_comment(self, comment_id: int):
        comment = await self.comment_repo.get_by_id(comment_id)

        if comment is None:
            raise NotFoundException("Comment not found")

        return comment

    async def get_task_comments(self, task_id: int):
        task = await self.task_repo.get_by_id(task_id)

        if task is None:
            raise NotFoundException("Task not found")

        return await self.comment_repo.get_by_task(task_id)

    async def update_comment(
        self,
        comment_id: int,
        user_id: int,
        content: str,
    ):
        comment = await self.comment_repo.get_by_id(comment_id)

        if comment is None:
            raise NotFoundException("Comment not found")

        if comment.user_id != user_id:
            raise ForbiddenException("You cannot update this comment")

        try:
            comment.content = content

            await self.session.commit()
            await self.session.refresh(comment)

            return comment

        except Exception:
            await self.session.rollback()
            raise

    async def delete_comment(
        self,
        comment_id: int,
        user_id: int,
    ):
        comment = await self.comment_repo.get_by_id(comment_id)

        if comment is None:
            raise NotFoundException("Comment not found")

        if comment.user_id != user_id:
            raise ForbiddenException("You cannot delete this comment")

        try:
            await self.comment_repo.delete(comment)

            await self.session.commit()

        except Exception:
            await self.session.rollback()
            raise

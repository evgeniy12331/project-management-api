
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.comment import Comment


class CommentRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, comment_id: int):
        stmt = select(Comment).where(
            Comment.id == comment_id
        )

        result = await self.session.execute(stmt)

        return result.scalar_one_or_none()

    async def get_by_task(
        self,
        task_id: int,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = (
            select(Comment)
            .where(Comment.task_id == task_id)
            .order_by(Comment.created_at.desc())
            .limit(limit)
            .offset(offset)
        )

        result = await self.session.execute(stmt)

        return list(result.scalars().all())

    async def get_by_author(
        self,
        user_id: int,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = (
            select(Comment)
            .where(Comment.user_id == user_id)
            .order_by(Comment.created_at.desc())
            .limit(limit)
            .offset(offset)
        )

        result = await self.session.execute(stmt)

        return list(result.scalars().all())

    async def create(
        self,
        task_id: int,
        user_id: int,
        content: str,
    ):
        comment = Comment(
            task_id=task_id,
            user_id=user_id,
            content=content,
        )

        self.session.add(comment)

        await self.session.flush()
        await self.session.refresh(comment)

        return comment

    async def update(
        self,
        comment: Comment,
        content: str,
    ):
        comment.content = content

        await self.session.flush()
        await self.session.refresh(comment)

        return comment

    async def delete(self, comment: Comment):
        await self.session.delete(comment)

        await self.session.flush()

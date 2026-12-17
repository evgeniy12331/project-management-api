from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.repositories.comment import CommentRepository
from app.repositories.task import TaskRepository

class CommentService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.comment_repo = CommentRepository(session)
        self.task_repo = TaskRepository(session)

    async def create(self, task_id: int, user_id: int, content: str):
        task = await self.task_repo.get_by_id(task_id)
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='task not found'
            )
        comment = await self.comment_repo.create(
            task_id=task_id,
            user_id=user_id,
            content=content
        )
        await self.session.commit()
        await self.session.refresh(content)
        return comment

    async def get_comment(self, comment_id: int):
        comment = await self.comment_repo.get_by_id(comment_id)
        if comment is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='comment not found'
            )
        return comment

    async def get_task_comment(self, task_id: int):
        task = self.task_repo.get_by_id(task_id)
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='task not found'
            )
        return await self.comment_repo.get_by_task(task_id)

    async def update_comment(self, comment_id: int, user_id: int , content: str):
        comment = await self.comment_repo.get_by_id(comment_id)
        if comment is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='comment not found'
            )
        if comment.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail='update comment'
            )
        comment.content = content
        await self.session.commit()
        await self.session.refresh(comment)
        return comment

    async def delete_comment(self, comment_id: int, user_id: int):
        comment = await self.comment_repo.get_by_id(comment_id)
        if comment is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='comment not found'
            )
        if comment.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail='delete comment'
            )
        await self.comment_repo.delete(comment)
        await self.session.commit()








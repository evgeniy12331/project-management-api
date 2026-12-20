
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_active_user

from app.services.comment import CommentService
from app.services.task import TaskService

from app.schemas.comment import (
    CommentCreate,
    CommentUpdate,
    CommentResponse,
)


router = APIRouter(
    tags=["Comments"]
)


def get_comment_service(
    session: AsyncSession = Depends(get_db),
):
    return CommentService(session)


def get_task_service(
    session: AsyncSession = Depends(get_db),
):
    return TaskService(session)


@router.post(
    "/tasks/{task_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_comment(
    task_id: int,
    comment_data: CommentCreate,
    current_user=Depends(get_current_active_user),
    task_service: TaskService = Depends(get_task_service),
    comment_service: CommentService = Depends(get_comment_service),
):
    await task_service.get_task(
        task_id=task_id,
        user_id=current_user.id,
    )

    return await comment_service.create(
        task_id=task_id,
        user_id=current_user.id,
        content=comment_data.content,
    )


@router.get(
    "/tasks/{task_id}/comments",
    response_model=list[CommentResponse],
)
async def get_task_comments(
    task_id: int,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user=Depends(get_current_active_user),
    task_service: TaskService = Depends(get_task_service),
    comment_service: CommentService = Depends(get_comment_service),
):
    await task_service.get_task(
        task_id=task_id,
        user_id=current_user.id,
    )

    return await comment_service.get_task_comments(
        task_id=task_id,
        limit=limit,
        offset=offset,
    )


@router.patch(
    "/comments/{comment_id}",
    response_model=CommentResponse,
)
async def update_comment(
    comment_id: int,
    comment_data: CommentUpdate,
    current_user=Depends(get_current_active_user),
    comment_service: CommentService = Depends(get_comment_service),
    task_service: TaskService = Depends(get_task_service),
):
    comment = await comment_service.get_comment(comment_id)

    await task_service.get_task(
        task_id=comment.task_id,
        user_id=current_user.id,
    )

    return await comment_service.update_comment(
        comment_id=comment_id,
        user_id=current_user.id,
        content=comment_data.content,
    )


@router.delete(
    "/comments/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_comment(
    comment_id: int,
    current_user=Depends(get_current_active_user),
    comment_service: CommentService = Depends(get_comment_service),
    task_service: TaskService = Depends(get_task_service),
):
    comment = await comment_service.get_comment(comment_id)

    await task_service.get_task(
        task_id=comment.task_id,
        user_id=current_user.id,
    )

    await comment_service.delete_comment(
        comment_id=comment_id,
        user_id=current_user.id,
    )

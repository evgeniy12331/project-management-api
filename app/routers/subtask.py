
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_active_user

from app.services.subtask import SubtaskService
from app.services.task import TaskService

from app.schemas.subtask import (
    SubtaskCreate,
    SubtaskUpdate,
    SubtaskResponse,
)

router = APIRouter(
    prefix="/tasks",
    tags=["Subtasks"],
)

def get_subtask_service(
    session: AsyncSession = Depends(get_db),
):
    return SubtaskService(session)

def get_task_service(
    session: AsyncSession = Depends(get_db),
):
    return TaskService(session)

@router.post(
    "/{task_id}/subtasks",
    response_model=SubtaskResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_subtask(
    task_id: int,
    subtask_data: SubtaskCreate,
    current_user=Depends(get_current_active_user),
    task_service: TaskService = Depends(get_task_service),
    subtask_service: SubtaskService = Depends(get_subtask_service),
):
    await task_service.get_task(
        task_id=task_id,
        user_id=current_user.id,
    )

    return await subtask_service.create_subtask(
        task_id=task_id,
        title=subtask_data.title,
        description=subtask_data.description,
    )

@router.get(
    "/{task_id}/subtasks",
    response_model=list[SubtaskResponse],
)
async def get_task_subtasks(
    task_id: int,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user=Depends(get_current_active_user),
    task_service: TaskService = Depends(get_task_service),
    subtask_service: SubtaskService = Depends(get_subtask_service),
):
    await task_service.get_task(
        task_id=task_id,
        user_id=current_user.id,
    )

    return await subtask_service.get_task_subtasks(
        task_id=task_id,
        limit=limit,
        offset=offset,
    )

@router.patch(
    "/subtasks/{subtask_id}",
    response_model=SubtaskResponse,
)
async def update_subtask(
    subtask_id: int,
    subtask_data: SubtaskUpdate,
    current_user=Depends(get_current_active_user),
    subtask_service: SubtaskService = Depends(get_subtask_service),
    task_service: TaskService = Depends(get_task_service),
):
    subtask = await subtask_service.get_subtask(subtask_id)

    await task_service.get_task(
        task_id=subtask.task_id,
        user_id=current_user.id,
    )

    return await subtask_service.update_subtask(
        subtask_id=subtask_id,
        title=subtask_data.title,
        description=subtask_data.description,
        status=subtask_data.status,
    )

@router.delete(
    "/subtasks/{subtask_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_subtask(
    subtask_id: int,
    current_user=Depends(get_current_active_user),
    subtask_service: SubtaskService = Depends(get_subtask_service),
    task_service: TaskService = Depends(get_task_service),
):
    subtask = await subtask_service.get_subtask(subtask_id)

    await task_service.get_task(
        task_id=subtask.task_id,
        user_id=current_user.id,
    )

    await subtask_service.delete_subtask(subtask_id)
from fastapi import APIRouter, Depends, Query

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.dependencies.auth import get_current_active_user

from app.models.user import User

from app.schemas.change_history import ChangeHistoryResponse

from app.services.change_history import ChangeHistoryService
from app.services.task import TaskService


router = APIRouter(tags=["Change History"])


@router.get(
    "/tasks/{task_id}/history",
    response_model=list[ChangeHistoryResponse],
)
async def get_task_history(
    task_id: int,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    task_service = TaskService(db)
    history_service = ChangeHistoryService(db)

    # Проверяем доступ пользователя к задаче
    await task_service.get_task(
        task_id=task_id,
        user_id=current_user.id,
    )

    return await history_service.get_task_history(
        task_id=task_id,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/history/{history_id}",
    response_model=ChangeHistoryResponse,
)
async def get_history(
    history_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    history_service = ChangeHistoryService(db)
    task_service = TaskService(db)

    history = await history_service.get_history(history_id)

    await task_service.get_task(
        task_id=history.task_id,
        user_id=current_user.id,
    )

    return history
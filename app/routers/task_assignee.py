from fastapi import APIRouter,Depends,status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.services.task_assignee import TaskAssigneeService
from app.services.task import TaskService
from app.schemas.taskAssignee import TaskAssigneeCreate,TaskAssigneeResponse


router = APIRouter(tags=['Task assignee'])

def get_task_assignee_service(session: AsyncSession = Depends(get_db)):
    return TaskAssigneeService(session)

def get_task_service(session: AsyncSession = Depends(get_db)):
    return TaskService(session)

@router.post('/{task_id}/assignees',response_model=TaskAssigneeResponse,status_code=status.HTTP_201_CREATED)
async def assign_user(task_id: int, assignee_data: TaskAssigneeCreate, current_user = Depends(get_current_active_user), task_service: TaskService = Depends(get_task_service), assignee_service: TaskAssigneeService = Depends(get_task_assignee_service)):
    await task_service.get_task(task_id=task_id, user_id=current_user.id)
    return await assignee_service.assign_user(task_id=task_id,user_id=assignee_data.id)

@router.get('/{task_id}/assignees',response_model=list[TaskAssigneeResponse])
async def get_task_assignees(task_id: int, current_user = Depends(get_current_active_user), task_service: TaskService = Depends(get_task_service), assignee_service: TaskAssigneeService = Depends(get_task_assignee_service)):
    await task_service.get_task(task_id=task_id, user_id=current_user.id)
    return await assignee_service.get_task_assignee(task_id=task_id)

@router.delete('/{task_id}/assignees/{user_id}',status_code=status.HTTP_204_NO_CONTENT)
async def remove_task_assignee(task_id: int, user_id: int, current_user = Depends(get_current_active_user), task_service: TaskService = Depends(get_task_service), assignee_service: TaskAssigneeService = Depends(get_task_assignees)):
    await task_service.get_task(task_id=task_id, user_id=current_user.id)
    await assignee_service.remove_assignee(task_id=task_id,user_id=user_id)





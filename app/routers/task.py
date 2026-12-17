from fastapi import APIRouter,Depends,Query,status
from app.core.database import get_db
from app.services.task import TaskService
from app.core.dependencies import get_current_active_user
from app.schemas.task import TaskCreate,TaskUpdate,TaskResponse
from sqlalchemy.ext.asyncio import AsyncSession
router = APIRouter(prefix='/tasks',
                   tags=['Tasks'])

def get_task_service(session: AsyncSession = Depends(get_db)):
    return TaskService(session)

@router.post('/project/{project_id}/tasks',response_model=TaskResponse,status_code=status.HTTP_201_CREATED)
async def create_task(project_id: int,task_data: TaskCreate, current_user = Depends(get_current_active_user), service: TaskService = Depends(get_task_service)):
    return await service.create(
        project_id=project_id,
        user_id=current_user.id,
        title=task_data.title,
        description=task_data.description,
        status=task_data.status,
        priority=task_data.priority,
        due_date=task_data.due_data
    )

@router.get('/project/{project_id}/tasks)',response_model=list[TaskResponse])
async def get_project_task(project_id: int, limit: int = Query(default=20,ge=1,le=100),
                           offset: int = Query(default=0,ge=0),
                           current_user = Depends(get_current_active_user),
                           services: TaskService = Depends(get_task_service)):
    return await services.get_project_tasks(
        project_id=project_id,
        user_id=current_user.id,
        limit=limit,
        offset=offset,
    )

@router.get('/{taskё_id}',response_model=TaskResponse)
async def get_task(task_id: int, current_user = Depends(get_current_active_user), services: TaskService = Depends(get_task_service)):
    return await services.get_task(
        task_id=task_id,
        user_id=current_user.id
    )

@router.patch('/{task_id}',response_model=TaskResponse)
async def update_task(task_id: int,task_data: TaskUpdate, current_user = Depends(get_current_active_user),services: TaskService = Depends(get_task_service)):
    return await services.update_task(
        task_id=task_id,
        user_id=current_user.id,
        title=task_data.title,
        description=task_data.description,
        status=task_data.status,
        priority=task_data.priority,
        due_date=task_data.due_data
    )

@router.delete('{task_id}',status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int, current_user = Depends(get_current_active_user), services = Depends(get_task_service)):
    await services.delete_task(
        task_id=task_id,
        user_id=current_user.id
    )
from fastapi import Query,Depends,APIRouter,Response,status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_active_user
from app.schemas.project import (ProjectCreate,ProjectUpdate,ProjectResponse)
from app.services.project import ProjectService

router = APIRouter(tags=['Project'])

@router.post('/',response_model=ProjectResponse,status_code=status.HTTP_201_CREATED)
async def create_project(project_data: ProjectCreate,session: AsyncSession = Depends(get_db),current_user = Depends(get_current_active_user)):
    project_service = ProjectService(session)
    return await project_service.create_project(owner_id=current_user.id,
                                                name=project_data.name,
                                                description=project_data.description)

@router.get('/', response_model=list[ProjectResponse],status_code=status.HTTP_200_OK)
async def get_my_project(limit: int = Query(default=20,ge=1,le=100),
                         offset: int = Query(default=0,ge=0),
                         session: AsyncSession = Depends(get_db),
                         current_user = Depends(get_current_active_user)):
    project_service = ProjectService(session)
    return await project_service.get_user_projects(owner_id=current_user.id,
                                                   limit=limit,
                                                   offset=offset)

@router.get('/{project_id}',response_model=ProjectResponse,status_code=status.HTTP_200_OK)
async def get_project(project_id: int, session: AsyncSession = Depends(get_db), current_user = Depends(get_current_active_user)):
    project_service = ProjectService(session)
    return await project_service.get_project(project_id)

@router.patch('/{project_id}',response_model=ProjectResponse,status_code=status.HTTP_200_OK)
async def update_project(project_id: int, project_data: ProjectUpdate,session: AsyncSession = Depends(get_db), current_user = Depends(get_current_active_user)):
    project_service = ProjectService(session)
    return await project_service.update_project(project_id=project_id,
                                                user_id=current_user.id,
                                                name=project_data.name,
                                                description=project_data.description)

@router.delete('/{project_id}',status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: int, session: AsyncSession = Depends(get_db), current_user = Depends(get_current_active_user)):
    project_service = ProjectService(session)
    await project_service.delete_project(project_id=project_id,user_id=current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


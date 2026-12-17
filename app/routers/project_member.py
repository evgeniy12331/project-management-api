from fastapi import APIRouter,Query,Response,Depends,status
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.project_member import ProjectMemberResponse,ProjectMemberCreate
from app.core.dependencies import get_current_active_user
from app.services.project_member import ProjectMemberService
from app.core.database import get_db
router = APIRouter(tags=['Project Members'])

@router.get('/my-membership', response_model=list[ProjectMemberResponse],status_code=status.HTTP_200_OK)
async def get_membership(limit: int = Query(default=20,ge=1,le=100), offset: int = Query(default=0,ge=0), session: AsyncSession = Depends(get_db), current_user = Depends(get_current_active_user)):
    members_service = ProjectMemberService(session)
    return await members_service.get_user_membership(
        user_id=current_user.id,
        limit=limit,
        offset=offset
    )

@router.get('/project/{project_id}/members', response_model=list[ProjectMemberResponse],status_code=status.HTTP_200_OK)
async def get_project_members(project_id: int, limit: int = Query(default=20,ge=1,le=100), offset: int = Query(default=0,ge=0), session: AsyncSession = Depends(get_db),current_user = Depends(get_current_active_user)):
    member_service = ProjectMemberService(session)
    return await member_service.get_project_members(
        project_id=project_id,
        user_id=current_user.id,
        limit=limit,
        offset=offset
    )

@router.post('/projects/{project_id}/members', response_model=list[ProjectMemberResponse],status_code=status.HTTP_201_CREATED)
async def add_project(project_id: int, member_data: ProjectMemberCreate,session: AsyncSession = Depends(get_db), current_user = Depends(get_current_active_user)):
    member_service = ProjectMemberService(session)
    return await member_service.add_member(
        project_id=project_id,
        owner_id=current_user.id,
        user_id=member_data.user_id,
        role=member_data.role
    )

@router.delete('/projects/{project_id}/members/{user_id}', status_code=status.HTTP_204_NO_CONTENT)
async def remove_project_member(project_id: int, user_id: int, session: AsyncSession = Depends(get_db), current_user = Depends(get_current_active_user)):
    member_service = ProjectMemberService(session)
    await member_service.remove_member(
        project_id=project_id,
        owner_id=current_user.id,
        user_id=user_id
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
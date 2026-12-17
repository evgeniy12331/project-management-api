from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from watchfiles import awatch

from app.core.database import get_db
from app.core.dependencies import get_current_active_user, get_current_admin
from app.schemas.user import UserUpdate, UserAdminUpdate, UserResponse
from app.services.user import UserService

router = APIRouter(tags=['Tags'])

@router.get('/me', response_model= UserResponse,status_code=status.HTTP_200_OK)
async def get_my_profile(session: AsyncSession = Depends(get_db), current_user = Depends(get_current_active_user)):
    user_service = UserService(session)
    return await user_service.get_by_id(current_user.id)

@router.patch('me', response_model=UserResponse, status_code=status.HTTP_200_OK)
async def update_my_profile(user_data: UserUpdate, session: AsyncSession = Depends(get_db), current_user = Depends(get_current_active_user)):
    user_service = UserService(session)
    return await user_service.update_profile(user_id=current_user.id, email=user_data.email,username=user_data.username,password=user_data.password)

@router.get('/', response_model= list[UserResponse],status_code=status.HTTP_200_OK)
async def get_users(limit: int = Query(default=20,ge=1,le=100),
                    offset: int = Query(default=0,ge=0),
                    session: AsyncSession = Depends(get_db),
                    current_admin = Depends(get_current_admin)):
    user_service = UserService(session)
    return await user_service.list_users(limit=limit,offset=offset)

@router.patch('/{user_id}', response_model = UserResponse, status_code=status.HTTP_200_OK)
async def admin_update_user(user_id: int, user_data: UserAdminUpdate, session: AsyncSession = Depends(get_db), current_admin = Depends(get_current_admin)):
    user_service = UserService(session)
    return await user_service.admin_update_user(user_id=user_id,user_data=user_data)


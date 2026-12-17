from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.user import UserCreate, UserLogin, UserResponse
from app.schemas.auth import TokenResponse, RefreshTokenRequest
from app.services.auth import AuthService


router = APIRouter(tags=['Authentication'])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def register(
    user_data: UserCreate,
    session: AsyncSession = Depends(get_db)
):
    auth_service = AuthService(session)

    user = await auth_service.register(
        email=user_data.email,
        username=user_data.username,
        password=user_data.password
    )

    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
async def login(
    user_data: UserLogin,
    session: AsyncSession = Depends(get_db)
):
    auth_service = AuthService(session)

    tokens = await auth_service.login(
        email=user_data.email,
        password=user_data.password
    )

    return tokens


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
async def refresh_tokens(
    token_data: RefreshTokenRequest,
    session: AsyncSession = Depends(get_db)
):
    auth_service = AuthService(session)

    tokens = await auth_service.refresh_tokens(
        refresh_token=token_data.refresh_token
    )

    return tokens

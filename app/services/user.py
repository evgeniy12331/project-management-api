from app.core.security import hash_password
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import (
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.models.user import User
from app.repositories.user import UserRepository


class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)


    async def get_by_id(self, user_id: int) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if user is None:
            raise NotFoundException("User not found")
        return user

    async def list_users(self, limit: int = 20, offset: int = 0) -> list[User]:
        return await self.user_repo.get_all(limit=limit, offset=offset)

    async def update_profile(
        self,
        user_id: int,
        email: str | None = None,
        username: str | None = None,
        password: str | None = None,
    ) -> User:
        user = await self.get_by_id(user_id)
        updates: dict[str, object] = {}

        if email is not None:
            normalized_email = email.strip().lower()
            existing = await self.user_repo.get_by_email(normalized_email)
            if existing is not None and existing.id != user.id:
                raise ConflictException("Email is already taken")
            updates["email"] = normalized_email

        if username is not None:
            normalized_username = username.strip()
            existing = await self.user_repo.get_by_username(normalized_username)
            if existing is not None and existing.id != user.id:
                raise ConflictException("Username is already taken")
            updates["username"] = normalized_username

        if password is not None:
            updates["hashed_password"] = hash_password(password)

        if not updates:
            return user

        try:
            updated_user = await self.user_repo.update(user, **updates)
            await self.session.commit()
        except IntegrityError:
            await self.session.rollback()
            raise ConflictException("Conflicting user data")

        return updated_user

    async def admin_update_user(
            self,
            user_id: int,
            user_data,
    ) -> User:
        user = await self.get_by_id(user_id)

        updates = user_data.model_dump(exclude_unset=True)

        if not updates:
            return user

        if "email" in updates:
            normalized_email = updates["email"].strip().lower()
            existing = await self.user_repo.get_by_email(normalized_email)

            if existing is not None and existing.id != user.id:
                raise ConflictException("Email is already taken")

            updates["email"] = normalized_email

        if "username" in updates:
            normalized_username = updates["username"].strip()
            existing = await self.user_repo.get_by_username(normalized_username)

            if existing is not None and existing.id != user.id:
                raise ConflictException("Username is already taken")

            updates["username"] = normalized_username

        try:
            updated_user = await self.user_repo.update(user, **updates)
            await self.session.commit()

        except IntegrityError:
            await self.session.rollback()
            raise ConflictException("Conflicting user data")

        return updated_user


    async def deactivate_user(self, user_id: int) -> User:
        user = await self.get_by_id(user_id)
        if not user.is_active:
            return user

        updated_user = await self.user_repo.update(user, is_active=False)
        await self.session.commit()
        return updated_user
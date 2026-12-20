from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.change_history import ChangeHistory

class ChangeHistoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, history_id: int):
        stmt = select(ChangeHistory).where(
            ChangeHistory.id == history_id
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_task(
        self,
        task_id: int,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = (
            select(ChangeHistory)
            .where(ChangeHistory.task_id == task_id)
            .order_by(ChangeHistory.changed_at.desc())
            .limit(limit)
            .offset(offset)
        )

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_user(
        self,
        user_id: int,
        limit: int = 20,
        offset: int = 0,
    ):
        stmt = (
            select(ChangeHistory)
            .where(ChangeHistory.changed_by_id == user_id)
            .order_by(ChangeHistory.changed_at.desc())
            .limit(limit)
            .offset(offset)
        )

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(
        self,
        task_id: int,
        changed_by_id: int,
        field_name: str,
        old_value: str | None,
        new_value: str | None,
    ):
        history = ChangeHistory(
            task_id=task_id,
            changed_by_id=changed_by_id,
            field_name=field_name,
            old_value=old_value,
            new_value=new_value,
        )

        self.session.add(history)
        await self.session.flush()
        await self.session.refresh(history)

        return history
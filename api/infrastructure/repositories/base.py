from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.infrastructure.database.models.models import Base

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    model: type[T]

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, obj_id):
        return await self.session.get(self.model, obj_id)

    async def get_one(self, **filters):
        stmt = select(self.model).filter_by(**filters)
        return await self.session.scalar(stmt)

    async def add(self, instance: T) -> T:
        self.session.add(instance)
        await self.session.flush()
        return instance

    async def commit(self) -> None:
        await self.session.commit()

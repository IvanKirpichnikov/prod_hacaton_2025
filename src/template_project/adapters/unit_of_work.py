import copy
from typing import Any, override

from sqlalchemy.ext.asyncio import AsyncSession

from template_project.application.common.entity import Entity
from template_project.application.common.unit_of_work import UnitOfWork


class DefaultUnitOfWork(UnitOfWork):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def add(self, *entities: Any) -> None:
        filtered_entities = [copy.copy(entity) if isinstance(entity, Entity) else entity for entity in entities]
        self._session.add_all(filtered_entities)
        await self._session.flush()

    @override
    async def commit(self) -> None:
        await self._session.commit()

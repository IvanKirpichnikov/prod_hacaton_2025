from abc import abstractmethod
from collections.abc import Sequence
from typing import Protocol

from template_project.application.vacancy.entity import Vacancy


class VacancyDataGateway(Protocol):
    @abstractmethod
    async def get_suitable(self, vector: list[float]) -> Sequence[Vacancy]:
        raise NotImplementedError

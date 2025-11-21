from decimal import Decimal
from typing import Any

from template_project.application.common.entity import Entity, to_entity
from template_project.application.common.enums import ExperienceType


@to_entity
class Vacancy(Entity[Any]):
    position: str
    from_salary: Decimal
    to_salary: Decimal
    experience_type: ExperienceType
    description: str
    key_skills: list[str]


@to_entity
class VacancyEmbedding(Entity[Any]):
    vacancy_id: Any
    vector: list[float]

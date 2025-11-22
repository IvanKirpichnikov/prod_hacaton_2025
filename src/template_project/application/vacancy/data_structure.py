from template_project.application.common.data_structure import to_data_structure
from template_project.application.vacancy.entity import Vacancy


@to_data_structure
class SuitableVacancy:
    vacancy: Vacancy
    resume_similarity: float

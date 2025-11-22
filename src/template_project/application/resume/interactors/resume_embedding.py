from collections.abc import Callable

from Levenshtein import ratio

from template_project.application.common.unit_of_work import UnitOfWork
from template_project.application.resume.entity import Resume, ResumeEmbedding
from template_project.application.resume.resume_prediction_generator import ResumePredictionGenerator
from template_project.application.resume.vector_generator import ResumeEmbeddingVectorGenerator
from template_project.application.vacancy.data_gateway import VacancyDataGateway
from template_project.application.vacancy.data_structure import SuitableVacancy


def suitable_vacancies_key(
    resume: Resume,
) -> Callable[[SuitableVacancy], tuple[bool, bool]]:
    def wrapper(suitable_vacancy: SuitableVacancy) -> tuple[bool, bool]:
        count_skills = 0
        ratio_skill_sum = 0.0
        for resum_key_skill in resume.key_skills:
            for suitable_resume_key_skill in suitable_vacancy.vacancy.key_skills:
                ratio_skill = ratio(resum_key_skill, suitable_resume_key_skill)
                if ratio_skill != 0:
                    count_skills += 1
                    ratio_skill_sum += ratio_skill

        try:
            matching_skills = ratio_skill_sum / count_skills
        except ZeroDivisionError:
            matching_skills = 0

        return resume.experience_type == suitable_vacancy.vacancy.experience_type, matching_skills >= 50

    return wrapper


class ResumeEmbeddingInteractor:
    def __init__(
        self,
        unit_of_work: UnitOfWork,
        vacancy_data_gateway: VacancyDataGateway,
        vector_generator: ResumeEmbeddingVectorGenerator,
        resume_prediction_generator: ResumePredictionGenerator,
    ) -> None:
        self.unit_of_work = unit_of_work
        self.vector_generator = vector_generator
        self.vacancy_data_gateway = vacancy_data_gateway
        self.resume_prediction_generator = resume_prediction_generator

    async def run(
        self,
        resume: Resume,
    ) -> None:
        vector = await self.vector_generator.generate(
            position=resume.position,
            about_me=resume.about_me,
            key_skills=resume.key_skills,
            experience_type=resume.experience_type,
        )
        resume_embedding = ResumeEmbedding.factory(
            resume_id=resume.id,
            vector=vector,
        )

        suitable_vacancies = await self.vacancy_data_gateway.get_suitable(resume_embedding.vector)
        suitable_vacancies_filtered = sorted(
            suitable_vacancies,
            key=suitable_vacancies_key(resume),
        )[:50]

        resume_prediction = await self.resume_prediction_generator.generate(
            resume=resume,
            suituble_vacancies=suitable_vacancies_filtered,
        )

        await self.unit_of_work.add(resume_embedding, resume_prediction)
        await self.unit_of_work.commit()

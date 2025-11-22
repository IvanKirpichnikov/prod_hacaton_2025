from collections.abc import Callable

from Levenshtein import ratio

from template_project.application.common.unit_of_work import UnitOfWork
from template_project.application.resume.entity import Resume, ResumeEmbedding, ResumePrediction
from template_project.application.resume.vector_generator import ResumeEmbeddingVectorGenerator
from template_project.application.vacancy.data_gateway import VacancyDataGateway
from template_project.application.vacancy.entity import Vacancy


def suitable_vacancies_key(
    resume: Resume,
) -> Callable[[Vacancy], bool]:
    def wrapper(vacancy: Vacancy) -> bool:
        count_skills = 0
        ratio_skill_sum = 0.0
        for resum_key_skill in resume.key_skills:
            for suitable_resume_key_skill in vacancy.key_skills:
                ratio_skill = ratio(resum_key_skill, suitable_resume_key_skill)
                if ratio_skill != 0:
                    count_skills += 1
                    ratio_skill_sum += ratio_skill

        try:
            matching_skills = ratio_skill_sum / count_skills
        except ZeroDivisionError:
            matching_skills = 0

        return resume.experience_type == vacancy.experience_type and matching_skills >= 50

    return wrapper


class ResumeEmbeddingPipeline:
    def __init__(
        self,
        unit_of_work: UnitOfWork,
        vacancy_data_gateway: VacancyDataGateway,
        vector_generator: ResumeEmbeddingVectorGenerator,
    ) -> None:
        self.unit_of_work = unit_of_work
        self.vacancy_data_gateway = vacancy_data_gateway
        self.vector_generator = vector_generator

    async def run(
        self,
        resume: Resume,
    ) -> ResumePrediction:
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
        )

        suitable_vacancies = suitable_vacancies_filtered[:50]

        # TODO: тут надо сделать отправку в ИИ

        await self.unit_of_work.add(resume_embedding)
        await self.unit_of_work.commit()

        raise NotImplementedError

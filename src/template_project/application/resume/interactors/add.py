from template_project.application.common.enums import ExperienceType
from template_project.application.common.identity_provider import IdentityProvider
from template_project.application.common.interactor import to_interactor
from template_project.application.common.unit_of_work import UnitOfWork
from template_project.application.resume.entity import Resume, ResumeId


@to_interactor
class AddResumeInteractor:
    unit_of_work: UnitOfWork
    identity_provider: IdentityProvider

    async def execute(
        self,
        position: str,
        about_me: str,
        key_skills: list[str],
        experience_type: ExperienceType,
    ) -> ResumeId:
        user = await self.identity_provider.get_current_user()

        resume = Resume.factory(
            user_id=user.id,
            position=position,
            about_me=about_me,
            key_skills=key_skills,
            experience_type=experience_type,
            down_resume_id=None,
            up_resume_id=None,
        )

        # TODO: тут надо сделать запуск фоновой таски для вычитывания подходящей вакансии

        await self.unit_of_work.add(resume)
        await self.unit_of_work.commit()

        return resume.id

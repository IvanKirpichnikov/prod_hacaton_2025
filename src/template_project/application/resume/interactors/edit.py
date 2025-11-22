from template_project.application.common.data_structure import to_data_structure
from template_project.application.common.enums import ExperienceType
from template_project.application.common.identity_provider import IdentityProvider
from template_project.application.common.interactor import to_interactor
from template_project.application.common.unit_of_work import UnitOfWork
from template_project.application.resume.data_gateway import ResumeDataGateway
from template_project.application.resume.entity import Resume, ResumeId
from template_project.application.resume.errors import ResumeDoesBelongUserError


@to_data_structure
class _Response:
    id: ResumeId
    position: str
    about_me: str
    key_skills: list[str]
    experience_type: ExperienceType


@to_interactor
class EditResumeInteractor:
    unit_of_work: UnitOfWork
    identity_provider: IdentityProvider
    resume_data_gateway: ResumeDataGateway

    async def execute(
        self,
        resume_id: ResumeId,
        position: str | None,
        about_me: str | None,
        key_skills: list[str] | None,
        experience_type: ExperienceType | None,
    ) -> _Response:
        user = await self.identity_provider.get_current_user()
        old_resume = await self.resume_data_gateway.load(resume_id)
        if old_resume.user_id != user.id:
            raise ResumeDoesBelongUserError

        new_position = position if position is not None else old_resume.position
        new_about_me = about_me if about_me is not None else old_resume.about_me
        new_key_skills = key_skills if key_skills is not None else old_resume.key_skills
        new_experience_type = experience_type if experience_type is not None else old_resume.experience_type

        new_resume = Resume.factory(
            user_id=user.id,
            position=new_position,
            about_me=new_about_me,
            key_skills=new_key_skills,
            experience_type=new_experience_type,
            down_resume_id=old_resume.id,
            up_resume_id=None,
        )

        await self.unit_of_work.add(new_resume)

        if old_resume.up_resume_id is None:
            old_resume.up_resume_id = new_resume.id

        await self.unit_of_work.commit()

        return _Response(
            id=new_resume.id,
            position=new_resume.position,
            about_me=new_resume.about_me,
            key_skills=new_resume.key_skills,
            experience_type=new_resume.experience_type,
        )

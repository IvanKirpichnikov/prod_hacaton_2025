from abc import abstractmethod

from template_project.application.common.enums import ExperienceType


class ResumeEmbeddingVectorGenerator:
    @abstractmethod
    async def generate(
        self,
        position: str,
        about_me: str,
        experience_type: ExperienceType,
        key_skills: list[str],
    ) -> list[float]:
        raise NotImplementedError

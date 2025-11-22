from typing import Final, override

from template_project.adapters.ml_api_gateway import MlApiGateway
from template_project.application.common.enums import ExperienceType
from template_project.application.resume.vector_generator import ResumeEmbeddingVectorGenerator

EMBEDDING_TEXT_TEMPLATE: Final = """
    Позиция: {position}
    Опыт: {experience_type}
    Ключевые навыки: {key_skills}
    Описание: {about_me}
"""


class DefaultResumeEmbeddingVectorGenerator(ResumeEmbeddingVectorGenerator):
    def __init__(self, ml_api_gateway: MlApiGateway) -> None:
        self._ml_api_gateway = ml_api_gateway

    @override
    async def generate(
        self,
        position: str,
        about_me: str,
        experience_type: ExperienceType,
        key_skills: list[str],
    ) -> list[float]:
        text = EMBEDDING_TEXT_TEMPLATE.format_map(
            {
                "position": position,
                "experience_type": experience_type,
                "key_skills": ", ".join(key_skills),
                "about_me": about_me,
            }
        )
        return await self._ml_api_gateway.generate_embedding(text)

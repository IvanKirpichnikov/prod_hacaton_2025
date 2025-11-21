from abc import abstractmethod
from typing import Protocol


class ResumeEmbeddingVectorGenerator(Protocol):
    @abstractmethod
    async def generate(
        self,
        position: str,
        about_me: str,
        key_skills: list[str],
    ) -> list[float]:
        raise NotImplementedError

from abc import abstractmethod
from collections.abc import Sequence
from typing import Protocol

from template_project.application.resume.entity import (
    Resume,
    ResumeEmbeddingId,
    ResumeId,
    ResumePrediction,
)


class ResumeDataGateway(Protocol):
    @abstractmethod
    async def get_suitable_resumes(self, embedding_id: ResumeEmbeddingId) -> Sequence[Resume]:
        raise NotImplementedError

    @abstractmethod
    async def load(self, resume_id: ResumeId) -> Resume:
        raise NotImplementedError


class ResumePredictionDataGateway(Protocol):
    @abstractmethod
    async def load_by_resume_id(self, resume_id: ResumeId) -> ResumePrediction | None:
        raise NotImplementedError

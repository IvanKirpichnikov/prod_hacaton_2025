from abc import abstractmethod
from typing import Protocol


class Embedder(Protocol):
    @abstractmethod
    async def encode(self, text: str) -> list[float]:
        raise NotImplementedError

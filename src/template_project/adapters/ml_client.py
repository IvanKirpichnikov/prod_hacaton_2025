from typing import cast

from httpx import AsyncClient


class MlApiGateway:
    def __init__(self, client: AsyncClient) -> None:
        self._client = client

    async def generate_embedding(self, text: str) -> list[float]:
        response = await self._client.post("/get_embedding", json={"text": text})
        return cast(list[float], response.json()["embedding"])

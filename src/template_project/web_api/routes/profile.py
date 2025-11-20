from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel

from template_project.application.user.entity import UserId
from template_project.application.user.profile.interactors.get_profile import GetProfileInteractor
from template_project.application.user.profile.interactors.patch_profile import (
    PatchProfileInteractor,
    PatchProfileRequest,
)

security = HTTPBearer()
router = APIRouter(route_class=DishkaRoute, tags=["Profile"], dependencies=[Depends(security)])


class GetProfileResponse(BaseModel):
    id: UserId
    email: str | None
    display_name: str | None
    first_name: str | None
    last_name: str | None
    avatar_url: str | None
    phone: str | None


@router.get("/profile")
async def get_profile(
    interactor: FromDishka[GetProfileInteractor],
) -> GetProfileResponse:
    response = await interactor.execute()
    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    return GetProfileResponse(
        id=response.id,
        email=response.email,
        display_name=response.display_name,
        first_name=response.first_name,
        last_name=response.last_name,
        avatar_url=response.avatar_url,
        phone=response.phone,
    )


class PatchProfileRequestModel(BaseModel):
    email: str | None = None
    display_name: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    avatar_url: str | None = None
    phone: str | None = None


class PatchProfileResponse(BaseModel):
    id: UserId
    email: str | None
    display_name: str | None
    first_name: str | None
    last_name: str | None
    avatar_url: str | None
    phone: str | None


@router.patch("/profile")
async def patch_profile(
    request: PatchProfileRequestModel,
    interactor: FromDishka[PatchProfileInteractor],
) -> PatchProfileResponse:
    patch_request = PatchProfileRequest(
        email=request.email,
        display_name=request.display_name,
        first_name=request.first_name,
        last_name=request.last_name,
        avatar_url=request.avatar_url,
        phone=request.phone,
    )
    response = await interactor.execute(patch_request)
    return PatchProfileResponse(
        id=response.id,
        email=response.email,
        display_name=response.display_name,
        first_name=response.first_name,
        last_name=response.last_name,
        avatar_url=response.avatar_url,
        phone=response.phone,
    )

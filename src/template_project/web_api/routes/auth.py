from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter
from pydantic import BaseModel, SecretStr

from template_project.application.auth_identity.interactors.sign_up import AuthIdentityInteractor
from template_project.application.common.containers import SecretString

router = APIRouter(route_class=DishkaRoute)


class UserSignUpRequest(BaseModel):
    email: str
    password: SecretStr


class UserSignUpResponse(BaseModel):
    access_token: str


@router.post("/auth/sign_up/email")
async def sign_up(
    request: UserSignUpRequest,
    interactor: FromDishka[AuthIdentityInteractor],
) -> UserSignUpResponse:
    response_interactor = await interactor.sign_up_email(
        email=request.email, password=SecretString(request.password.get_secret_value())
    )
    return UserSignUpResponse(
        access_token=response_interactor.access_token,
    )

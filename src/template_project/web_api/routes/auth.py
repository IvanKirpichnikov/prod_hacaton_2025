from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, SecretStr

from template_project.application.auth_identity.errors import AuthError, InvalidCodeError
from template_project.application.auth_identity.interactors.sign_up import AuthIdentityInteractor
from template_project.application.common.containers import SecretString

router = APIRouter(route_class=DishkaRoute)


class EmailSignUpRequest(BaseModel):
    email: str
    password: SecretStr


class EmailSignUpResponse(BaseModel):
    access_token: str


@router.post("/auth/sign_up/email")
async def sign_up_email(
    request: EmailSignUpRequest,
    interactor: FromDishka[AuthIdentityInteractor],
) -> EmailSignUpResponse:
    response_interactor = await interactor.sign_up_email(
        email=request.email, password=SecretString(request.password.get_secret_value())
    )
    return EmailSignUpResponse(
        access_token=response_interactor.access_token,
    )


class YandexSignUpRequest(BaseModel):
    code: str


class YandexSignUpResponse(BaseModel):
    access_token: str


@router.post("/auth/sign_up/yandex")
async def sign_up_yandex(
    request: YandexSignUpRequest,
    interactor: FromDishka[AuthIdentityInteractor],
) -> YandexSignUpResponse:
    try:
        response_interactor = await interactor.sign_up_yandex(code=request.code)

    except (InvalidCodeError, AuthError) as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication failed") from error

    return YandexSignUpResponse(access_token=response_interactor.access_token)

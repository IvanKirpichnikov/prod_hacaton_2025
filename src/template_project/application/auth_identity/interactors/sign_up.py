from template_project.application.access_token.cryptographer import AccessTokenCryptographer
from template_project.application.access_token.entity_factory import AccessTokenFactory
from template_project.application.auth_identity.data_gateway import AuthIdentityDataGateway
from template_project.application.auth_identity.entity import AuthIdentity, AuthMethod
from template_project.application.auth_identity.errors import UserAlreadyExistsError
from template_project.application.common.containers import SecretString
from template_project.application.common.data_structure import to_data_structure
from template_project.application.common.interactor import to_interactor
from template_project.application.common.unit_of_work import UnitOfWork
from template_project.application.user.entity import User, UserId
from template_project.application.user.password_utils import PasswordHasher


@to_data_structure
class UserSignUpResponse:
    user_id: UserId
    access_token: str


@to_interactor
class AuthIdentityInteractor:
    unit_of_work: UnitOfWork
    password_hasher: PasswordHasher
    auth_identity_data_gateway: AuthIdentityDataGateway
    access_token_factory: AccessTokenFactory
    access_token_cryptographer: AccessTokenCryptographer

    async def sign_up_email(
        self,
        email: str,
        password: SecretString,
    ) -> UserSignUpResponse:
        existing_user = await self.auth_identity_data_gateway.load_by_method_and_identifier(
            method=AuthMethod.EMAIL,
            identifier=email,
        )

        if existing_user:
            raise UserAlreadyExistsError(identifier=email, auth_method=AuthMethod.EMAIL)

        hashed_password = self.password_hasher.hash(password)

        user = User.factory(
            email=email,
            hashed_password=hashed_password,
        )

        auth_identity = AuthIdentity.factory(
            user_id=user.id,
            method=AuthMethod.EMAIL,
            identifier=email,
            secret_key=hashed_password,
        )

        access_token = self.access_token_factory.execute(user.id)
        crypted_access_token = self.access_token_cryptographer.crypto(access_token.id)

        for entity in (user, auth_identity, access_token):
            await self.unit_of_work.add(entity)

        await self.unit_of_work.commit()

        return UserSignUpResponse(user_id=user.id, access_token=crypted_access_token)

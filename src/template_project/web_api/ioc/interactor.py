from dishka import BaseScope, Provider, Scope, provide_all

from template_project.application.auth_identity.interactors.sign_in import SignInInteractor
from template_project.application.auth_identity.interactors.sign_up import SignUpInteractor


class InteractorProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    interactors = provide_all(
        SignInInteractor,
        SignUpInteractor,
    )

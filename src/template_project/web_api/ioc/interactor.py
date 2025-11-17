from dishka import BaseScope, Provider, Scope, provide_all

from template_project.application.auth_identity.interactors.sign_up import AuthIdentityInteractor


class InteractorProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    interactors = provide_all(
        AuthIdentityInteractor,
    )

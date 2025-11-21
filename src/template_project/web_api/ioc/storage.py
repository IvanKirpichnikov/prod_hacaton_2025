from dishka import BaseScope, Provider, Scope, WithParents, provide

from template_project.adapters.s3_storage import S3FileStorage


class StorageProvider(Provider):
    scope: BaseScope | None = Scope.APP

    s3_file_storage = provide(WithParents[S3FileStorage])

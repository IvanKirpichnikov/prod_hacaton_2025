from template_project.application.common.errors import ApplicationError, to_error


@to_error
class NotificationDeviceNotFoundError(ApplicationError):
    pass

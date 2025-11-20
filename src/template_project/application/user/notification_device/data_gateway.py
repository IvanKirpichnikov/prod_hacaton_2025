from abc import abstractmethod
from typing import Protocol

from template_project.application.user.entity import UserId
from template_project.application.user.notification_device.entity import NotificationDevice


class NotificationDeviceDataGateway(Protocol):
    @abstractmethod
    async def load_by_user_id(self, user_id: UserId) -> NotificationDevice | None:
        raise NotImplementedError

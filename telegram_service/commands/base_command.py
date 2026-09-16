from abc import ABC, abstractmethod


class BaseTelegramCommand(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Telegram command name.

        Example:
            res
            status
            start
        """
        raise NotImplementedError

    @abstractmethod
    async def handle(self, update, context):
        """
        Handle Telegram command.
        """
        raise NotImplementedError
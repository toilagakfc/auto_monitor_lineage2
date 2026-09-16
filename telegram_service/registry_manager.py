from telegram.ext import CommandHandler,CallbackQueryHandler


class RegistryManager:
    """
    Registry responsible for storing Telegram commands
    and registering them into python-telegram-bot Application.
    """

    def __init__(self):
        self._commands = {}
        self._callbacks = []
    def registerCommand(self, command):
        """
        Register a command instance.

        Example:
            registry.register(
                ResCommand(...)
            )
        """

        name = command.name
        

        if name in self._commands:
            raise ValueError(
                f"Telegram command '/{name}' is already registered."
            )

        self._commands[name] = command

    def registerCallback(self,callback):
        self._callbacks.append(callback)
        
    def register_to(self, application):
        """
        Register all commands into Telegram Application.
        """

        for command in self._commands.values():

            handler = CommandHandler(
                command.name,
                command.handle
            )

            application.add_handler(handler)

        for callback in self._callbacks:
            handler = CallbackQueryHandler(callback.handle)
            application.add_handler(handler)
            
    def get_command(self, name):
        """
        Get registered command.
        """

        return self._commands.get(name)

    def get_all_commands(self):
        """
        Return all registered commands.
        """

        return list(self._commands.values())

    def count_commands(self):
        return len(self._commands)
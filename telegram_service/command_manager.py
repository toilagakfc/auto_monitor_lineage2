from telegram_service.registry_manager import RegistryManager
from telegram_service.commands import *
from telegram_service.callbackqueryinline import *

class CommandManager:
    
    """
    Create and register Telegram commands.
    """

    def __init__(
        self,
        executor=None,
        log_callback=None,
        row_callback=None,
        res_width=1280,
        res_height=720,
        chat_id_callback=None,
        auto_res_callback=None,
        stop_res_callback=None
    ):
        self._executor = executor
        self._log_callback = log_callback
        self._row_callback = row_callback
        self._res_width = res_width
        self._res_height = res_height
        self._chat_id_callback = chat_id_callback
        self._auto_res_callback = auto_res_callback
        self._stop_res_callback = stop_res_callback

        self._registry = RegistryManager()

    def initialize(self):
        """
        Initialize all Telegram commands.
        """

        self._register_commands()
        self._register_callback()

    def _register_callback(self):
        """
        Register application Callback here.

        """
        self._registry.registerCallback(
            CheckCallBack(
                log_callback=self._log,
                row_callback=self._row_callback,
                res_width=self._res_width,
                res_height=self._res_height,
                chat_id_callback=self._chat_id_callback
            )
        )

        
    def _register_commands(self):
        """
        Register application commands here.

        Adding a new command only requires one line.
        """

        self._registry.registerCommand(
            CheckCommand(
                log_callback=self._log,
                row_callback=self._row_callback,
                chat_id_callback=self._chat_id_callback
            )
        )
        self._registry.registerCommand(StartCommand(log_callback=self._log))
        self._registry.registerCommand(
            AutoResCommand(
                start_callback=self._auto_res_callback,
                chat_id_callback=self._chat_id_callback,
                log_callback=self._log
            )
        )
        self._registry.registerCommand(
            StopResCommand(
                stop_callback=self._stop_res_callback,
                chat_id_callback=self._chat_id_callback,
                log_callback=self._log
            )
        )
        self._registry.registerCommand(
            ResCommand(
                log_callback=self._log,
                row_callback=self._row_callback,
                res_width=self._res_width,
                res_height=self._res_height,
                chat_id_callback=self._chat_id_callback
            )
        )

    def register_to(self, application):
        """
        Register all commands into Telegram Application.
        """

        self._registry.register_to(application)

        self._log(
            f"Registered "
            f"{self._registry.count_commands()} "
            f"Telegram command(s)."
        )

    def get_registry(self):
        return self._registry

    def _log(self, message: str):
        if self._log_callback:
            self._log_callback(message)
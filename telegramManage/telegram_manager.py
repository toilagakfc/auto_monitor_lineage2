import asyncio
import threading
from concurrent.futures import ThreadPoolExecutor

from PyQt5.QtCore import QObject, pyqtSignal

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from telegramManage.command_parser import CommandParser


class TelegramManager(QObject):
    status_changed = pyqtSignal(str)
    log_message = pyqtSignal(str)

    def __init__(self):
        super().__init__()

        self._token = None
        self._application = None
        self._thread = None
        self._loop = None
        self._stopping = False
        self._chat_id = None  # Store the chat_id for sending messages

        # Future-proof: replace/resize this executor as workload grows.
        self._executor = ThreadPoolExecutor(
            max_workers=5,
            thread_name_prefix="res-worker"
        )

    def connect(self, token: str, chat_id: str):
        if self._thread and self._thread.is_alive():
            self.log_message.emit("Telegram listener is already running.")
            return

        self._token = token
        self._chat_id = chat_id
        self._stopping = False
        self._thread = threading.Thread(
            target=self._run_telegram_thread,
            name="telegram-listener",
            daemon=True
        )
        self._thread.start()

    def _run_telegram_thread(self):
        try:
            asyncio.run(self._telegram_main())
        except Exception as exc:
            if not self._stopping:
                self.log_message.emit(f"Telegram listener error: {exc}")
                self.status_changed.emit("Connection Error")

    async def _telegram_main(self):
        self._loop = asyncio.get_running_loop()

        self._application = (
            Application.builder()
            .token(self._token)
            .build()
        )

        self._application.add_handler(
            CommandHandler("res", self._handle_res)
        )

        # Initialize + start + polling manually so lifecycle is explicit.
        await self._application.initialize()
        await self._application.start()

        # Validate the token and obtain bot information.
        bot = await self._application.bot.get_me()

        self.status_changed.emit("Connected")
        self.log_message.emit(
            f"Telegram connected: @{bot.username or bot.id}"
        )

        # Send "bot started" to the bot's own chat is not possible because
        # Telegram bots cannot initiate a conversation with a user.
        # Instead, we log the startup event. If a target chat_id is later
        # configured, send_message(chat_id, "bot started") can be added.
        self.log_message.emit("Bot started")
        
        await self._application.updater.start_polling(
            allowed_updates=Update.ALL_TYPES
        )
        await self._application.bot.send_message(
                    chat_id=self._chat_id,
                    text="bot started"
                )
        # Keep this asyncio loop alive until disconnect is requested.
        while not self._stopping:
            await asyncio.sleep(0.25)

        await self._shutdown_application()

    async def _shutdown_application(self):
        try:
            if self._application and self._application.updater.running:
                await self._application.updater.stop()

            if self._application and self._application.running:
                await self._application.stop()

            if self._application:
                await self._application.shutdown()

        finally:
            self._application = None
            self._loop = None
            self.status_changed.emit("Disconnected")
            self.log_message.emit("Telegram disconnected")

    async def _handle_res(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.effective_message.text if update.effective_message else ""
        parsed = CommandParser.parse(text)

        if not parsed or parsed.command != "/res":
            return

        if not parsed.argument:
            self.log_message.emit("Invalid /res command: missing name")
            return

        name = parsed.argument
        self.log_message.emit(f"Received command: /res {name}")

        # Business logic runs outside the Telegram event-loop thread.
        self._executor.submit(self._process_res, name)

    @staticmethod
    def _process_res(name: str):
        from services.res_service import ResService
        ResService.process_res(name)

    def disconnect(self):
        self._stopping = True

        if self._loop and self._loop.is_running():
            # Wake the asyncio loop so it can observe _stopping quickly.
            self._loop.call_soon_threadsafe(lambda: None)
        elif not self._thread or not self._thread.is_alive():
            self.status_changed.emit("Disconnected")

    def wait_for_shutdown(self, timeout=5000):
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout / 1000)

        self._executor.shutdown(wait=False, cancel_futures=True)

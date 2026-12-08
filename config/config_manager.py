import configparser

from config.static_value import StaticValues
from utils.function import Functions


class ConfigManager:

    def load(self):
        config = configparser.ConfigParser()
        config.read(StaticValues.FileIni, encoding="utf-8")

        if not config.has_section("Main"):
            config.add_section("Main")

        defaults = {
            "RES_WIDTH": StaticValues.RES_WIDTH,
            "RES_HEIGHT": StaticValues.RES_HEIGHT,
        }
        added_defaults = False
        for key, value in defaults.items():
            if not config.has_option("Main", key):
                config.set("Main", key, str(value))
                added_defaults = True

        if added_defaults:
            with open(StaticValues.FileIni, "w", encoding="utf-8") as file:
                config.write(file)

        return {
            "token": Functions.ReadNWriteIni("TELEGRAM", "token", StaticValues.token),
            "chat_id": Functions.ReadNWriteIni("TELEGRAM", "chatid", StaticValues.chat_id),
            "W": int(Functions.ReadNWriteIni("Main","W",StaticValues.W)),
            "H": int(Functions.ReadNWriteIni("Main","H",StaticValues.H)),
            "MAXROWS": int(Functions.ReadNWriteIni("Main","MAXROWS",StaticValues.MAXROWS)),
            "RES_WIDTH": config.getint("Main", "RES_WIDTH"),
            "RES_HEIGHT": config.getint("Main", "RES_HEIGHT"),
        }

    def save_telegram(self, token, chat_id):

        config = configparser.ConfigParser()
        config.read(StaticValues.FileIni)

        if not config.has_section("TELEGRAM"):
            config.add_section("TELEGRAM")

        config.set("TELEGRAM", "token", token)
        config.set("TELEGRAM", "chatid", chat_id)

        with open(StaticValues.FileIni, "w") as f:
            config.write(f)
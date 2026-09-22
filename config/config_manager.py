import configparser

from config.static_value import StaticValues
from utils.function import Functions


class ConfigManager:

    def load(self):

        return {
            "token": Functions.ReadNWriteIni("TELEGRAM", "token", StaticValues.token),
            "chat_id": Functions.ReadNWriteIni("TELEGRAM", "chatid", StaticValues.chat_id),
            "W": int(Functions.ReadNWriteIni("Main","W",StaticValues.W)),
            "H": int(Functions.ReadNWriteIni("Main","H",StaticValues.H)),
            "MAXROWS": int(Functions.ReadNWriteIni("Main","MAXROWS",StaticValues.MAXROWS))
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
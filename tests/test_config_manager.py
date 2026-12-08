import configparser
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from config.config_manager import ConfigManager
from config.static_value import StaticValues


class ConfigManagerTests(unittest.TestCase):
    def test_adds_default_resurrection_dimensions_to_existing_config(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.ini"
            config_path.write_text(
                "[Main]\nmaxrows = 3\nw = 720\nh = 500\n\n"
                "[TELEGRAM]\ntoken =\nchatid =\n",
                encoding="utf-8",
            )

            with patch.object(StaticValues, "FileIni", str(config_path)):
                settings = ConfigManager().load()

            self.assertEqual(settings["RES_WIDTH"], StaticValues.RES_WIDTH)
            self.assertEqual(settings["RES_HEIGHT"], StaticValues.RES_HEIGHT)

            config = configparser.ConfigParser()
            config.read(config_path, encoding="utf-8")
            self.assertEqual(
                config.getint("Main", "RES_WIDTH"),
                StaticValues.RES_WIDTH,
            )
            self.assertEqual(
                config.getint("Main", "RES_HEIGHT"),
                StaticValues.RES_HEIGHT,
            )


if __name__ == "__main__":
    unittest.main()

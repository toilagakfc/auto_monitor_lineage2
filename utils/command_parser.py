from dataclasses import dataclass
from typing import Optional


@dataclass
class ParsedCommand:
    command: str
    argument: Optional[str] = None


class CommandParser:
    @staticmethod
    def parse(text: str) -> Optional[ParsedCommand]:
        if not text:
            return None

        text = text.strip()
        if not text:
            return None

        parts = text.split(maxsplit=1)
        command = parts[0].split("@", 1)[0].lower()
        argument = parts[1].strip() if len(parts) > 1 else None

        return ParsedCommand(command=command, argument=argument)

import shutil
from pathlib import Path

import yaml

from ballot.core.metaclasses import SingletonMeta
from ballot.core.exceptions import EmptyConfigError, ConfigLoadError


class Config(metaclass=SingletonMeta):
    def __init__(self, **kwds) -> None:
        self.__dict__.update(kwds)

    @classmethod
    def from_path(cls, path: Path) -> "Config":
        data = yaml.load(path.read_text("utf-8"), yaml.FullLoader)
        if data is None:
            raise EmptyConfigError

        return cls(**data)

    @staticmethod
    def create_config():
        shutil.copy("config.template.yml", "config.yml")


attempts = 2  # для создания и чтения
created = False

for _ in range(attempts):
    try:
        Config.from_path(Path("config.yml"))
        break
    except FileNotFoundError, EmptyConfigError:
        if not created:
            Config.create_config()
            created = True
else:
    raise ConfigLoadError

from __future__ import annotations

import os
from configparser import ConfigParser
from importlib.resources import files

from dotenv import load_dotenv


class Config:
    _instance = None

    def __new__(cls: type[Config]) -> Config:
        if cls._instance is None:
            settings = cls._read_ini()
            instance = super().__new__(cls)
            instance._settings = settings
            cls._instance = instance
        return cls._instance

    @staticmethod
    def _read_ini() -> ConfigParser:
        config_file = files("src.main") / "resources" / "config.ini"
        settings = ConfigParser()

        with config_file.open("r", encoding="utf-8-sig") as configfile:
            settings.read_file(configfile)

        return settings

    @classmethod
    def fetch(cls: type[Config], key: str) -> str:
        load_dotenv()
        config = cls()
        if key == "base_url":
            return os.getenv("SCAMBANK_API_BASE_URL", config._settings["api"][key])
        return config._settings["api"][key]

import json
from pathlib import Path
from typing import Any

from app.core import settings


class Translator:
    def __init__(self, locales_dir: Path, lang: str = "en"):
        self._lang = lang
        self._locales_dir = locales_dir
        self._cache: dict[str, dict[str, Any]] = {}
        self.load_locales()

    def force_set_lang(self, lang):
        self._lang = lang

    def load_locales(self) -> None:
        """Загружает все языковые файлы в оперативную память при старте."""
        for file_path in self._locales_dir.glob("*.json"):
            lang_code = file_path.stem
            with open(file_path, "r", encoding="utf-8") as f:
                self._cache[lang_code] = json.load(f)
        print(f"🌍 Загружены локализации для языков: {list(self._cache.keys())}")

    def _get_lang_data(self):
        return self._cache.get(
            self._lang, self._cache.get("en", {})
        )

    def get(self, key: str, only_title=False, only_title_reverse=False,
            **kwargs: Any) -> str | dict[str, str]:
        """
        Достает текст из кэша по точечной нотации и подставляет аргументы.
        """
        lang_data = self._get_lang_data()
        keys = key.split(".")
        val = lang_data

        for k in keys:
            if isinstance(val, dict):
                val = val.get(k)
            else:
                val = None
                break

        if not val:
            return f"[{key}]"

        # Если есть переменные для подстановки, форматируем строку
        if kwargs and isinstance(val, str):
            return val.format(**kwargs)

        if isinstance(val, dict):
            if only_title:
                val = {i: j["title"] for i, j in val.items()}
            elif only_title_reverse:
                val = {j["title"]: i for i, j in val.items()}

        return val


LOCALES_PATH = Path(settings.paths.locales)
i18n = Translator(LOCALES_PATH)

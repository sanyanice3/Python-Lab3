"""Сущность предметной области: элемент медиатеки."""
from dataclasses import dataclass, asdict
from datetime import date

from .exceptions import InvalidItemError

# Допустимые категории
ALLOWED_CATEGORIES = ("film", "music", "podcast", "audiobook")
MIN_YEAR = 1850


@dataclass(frozen=True)
class MediaItem:
    """Элемент медиатеки.

    frozen=True: после создания объект менять нельзя,
    поэтому инварианты, проверенные при создании, не сломаются потом.
    """
    item_id: str
    title: str
    category: str
    year: int
    author: str              # поле варианта №1
    duration_minutes: int    # поле варианта №2

    def __post_init__(self):
        # Проверки выполняются при создании. Если что-то не так - исключение,
        # и объект не появится вообще (значит, и в каталог не попадёт).
        if not isinstance(self.item_id, str) or not self.item_id.strip():
            raise InvalidItemError("item_id должен быть непустой строкой")
        if not isinstance(self.title, str) or not self.title.strip():
            raise InvalidItemError("title должен быть непустой строкой")
        if self.category not in ALLOWED_CATEGORIES:
            raise InvalidItemError(
                f"category должна быть одной из {ALLOWED_CATEGORIES}, "
                f"получено: {self.category!r}")
        # bool - подкласс int, поэтому исключаем его отдельно
        if not isinstance(self.year, int) or isinstance(self.year, bool):
            raise InvalidItemError("year должен быть целым числом")
        if not MIN_YEAR <= self.year <= date.today().year:
            raise InvalidItemError(
                f"year должен быть в диапазоне {MIN_YEAR}..{date.today().year}")
        if not isinstance(self.author, str) or not self.author.strip():
            raise InvalidItemError("author должен быть непустой строкой")
        if (not isinstance(self.duration_minutes, int)
                or isinstance(self.duration_minutes, bool)
                or self.duration_minutes <= 0):
            raise InvalidItemError(
                "duration_minutes должен быть положительным целым числом")

    def to_dict(self):
        """Превратить объект в обычный словарь (для JSON)."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        """Создать объект из словаря (после чтения JSON). Проверяет данные."""
        if not isinstance(data, dict):
            raise InvalidItemError("элемент должен быть объектом (словарём)")
        fields = ["item_id", "title", "category", "year",
                  "author", "duration_minutes"]
        for name in fields:
            if name not in data:
                raise InvalidItemError(f"нет поля {name!r}")
        return cls(**{name: data[name] for name in fields})

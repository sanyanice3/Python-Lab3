"""Каталог объектов медиатеки."""
from .exceptions import DuplicateIdError, ItemNotFoundError, InvalidItemError
from .models import MediaItem


class Catalog:
    """Каталог элементов медиатеки.

    Хранение: словарь {item_id: MediaItem}.
    Порядок итерации: в порядке добавления (dict в Python 3.7+ хранит
    порядок вставки). Это документированный и детерминированный порядок.
    """

    def __init__(self):
        self._items = {}

    def add(self, item):
        """Добавить элемент. Дубликат ID запрещён."""
        if not isinstance(item, MediaItem):
            raise InvalidItemError("в каталог можно добавлять только MediaItem")
        if item.item_id in self._items:
            raise DuplicateIdError(f"ID {item.item_id!r} уже есть в каталоге")
        self._items[item.item_id] = item

    def get(self, item_id):
        """Найти элемент по ID (через словарь)."""
        if item_id not in self._items:
            raise ItemNotFoundError(f"ID {item_id!r} не найден")
        return self._items[item_id]

    def remove(self, item_id):
        """Удалить элемент по ID. Если его нет - ItemNotFoundError."""
        if item_id not in self._items:
            raise ItemNotFoundError(f"ID {item_id!r} не найден")
        return self._items.pop(item_id)

    def find_by_category(self, category):
        """Все элементы категории. Возвращает НОВЫЙ список."""
        return [item for item in self._items.values()
                if item.category == category]

    def find_by_name(self, query):
        """Поиск по подстроке в названии без учёта регистра.
        Возвращает НОВЫЙ список."""
        query = query.casefold()
        return [item for item in self._items.values()
                if query in item.title.casefold()]

    def replace_all(self, items):
        """Заменить всё содержимое каталога списком items.

        Сначала собираем новый словарь, и только если всё хорошо -
        подменяем старый. Так при ошибке каталог не меняется.
        """
        new_items = {}
        for item in items:
            if not isinstance(item, MediaItem):
                raise InvalidItemError("можно заменять только на MediaItem")
            if item.item_id in new_items:
                raise DuplicateIdError(f"ID {item.item_id!r} повторяется")
            new_items[item.item_id] = item
        self._items = new_items

    def __len__(self):
        return len(self._items)

    def __iter__(self):
        # Итерируем по копии списка, чтобы внутренний словарь был в безопасности
        return iter(list(self._items.values()))

    def __contains__(self, item_id):
        return item_id in self._items

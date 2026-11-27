"""Сохранение и загрузка каталога в JSON."""
import json

from .exceptions import (CatalogError, CorruptedFileError,
                         UnsupportedFormatVersionError)
from .models import MediaItem

FORMAT_VERSION = 1  # версия структуры файла, а не содержимого каталога


def save_to_json(catalog, path):
    """Сохранить каталог в JSON-файл."""
    data = {
        "format_version": FORMAT_VERSION,
        "items": [item.to_dict() for item in catalog],
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_from_json(catalog, path):
    """Загрузить каталог из JSON-файла в переданный каталог.

    Сначала читаем и проверяем ВСЁ во временные переменные.
    Только в самом конце вызываем catalog.replace_all(...).
    Поэтому при любой ошибке существующий каталог остаётся как был.
    """
    # 1. Читаем файл и разбираем JSON
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise CorruptedFileError(f"файл не является корректным JSON: {e}")

    # 2. Проверяем структуру корня
    if not isinstance(data, dict):
        raise CorruptedFileError("корень документа должен быть объектом")
    if "format_version" not in data:
        raise CorruptedFileError("нет поля format_version")

    # 3. Проверяем версию
    version = data["format_version"]
    if isinstance(version, bool) or version != FORMAT_VERSION:
        raise UnsupportedFormatVersionError(
            f"версия {version!r} не поддерживается "
            f"(поддерживается {FORMAT_VERSION})")

    # 4. Проверяем список элементов
    raw_items = data.get("items")
    if not isinstance(raw_items, list):
        raise CorruptedFileError("поле items должно быть списком")

    # 5. Создаём объекты (они сами проверяют инварианты)
    new_items = []
    try:
        for raw in raw_items:
            new_items.append(MediaItem.from_dict(raw))
        # 6. Только теперь меняем каталог (проверит ещё и дубликаты ID)
        catalog.replace_all(new_items)
    except CatalogError as e:
        raise CorruptedFileError(f"неверные данные в файле: {e}")

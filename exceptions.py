"""Предметные исключения каталога медиатеки."""


class CatalogError(Exception):
    """Базовая ошибка каталога. Все остальные ошибки наследуются от неё."""


class InvalidItemError(CatalogError):
    """Неверная сущность (нарушен инвариант)."""


class DuplicateIdError(CatalogError):
    """Объект с таким ID уже есть в каталоге."""


class ItemNotFoundError(CatalogError):
    """Объект с таким ID не найден."""


class UnsupportedFormatVersionError(CatalogError):
    """Версия формата файла не поддерживается загрузчиком."""


class CorruptedFileError(CatalogError):
    """Файл повреждён: не JSON или неверная структура/данные."""

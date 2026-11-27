# Лабораторная работа 3. Каталог объектов (медиатека)

Каталог элементов медиатеки (фильмы, музыка, подкасты, аудиокниги) на Python.
Элементы хранятся в словаре, каталог умеет сохраняться в JSON и загружаться из него.

## Структура проекта

```
media_catalog/
    __init__.py     # собирает публичные классы и функции пакета
    exceptions.py   # предметные исключения
    models.py       # сущность MediaItem (dataclass)
    catalog.py      # класс Catalog
    storage.py      # сохранение и загрузка JSON
demo.py             # демонстрационный скрипт
test_catalog.py     # тесты (unittest)
```

## Сущность MediaItem

| Поле | Описание |
|------|----------|
| `item_id` | уникальный строковый идентификатор |
| `title` | название |
| `category` | `film`, `music`, `podcast` или `audiobook` |
| `year` | год выпуска (от 1850 до текущего) |
| `author` | автор / режиссёр / исполнитель |
| `duration_minutes` | длительность в минутах (> 0) |

Инварианты проверяются при создании объекта. Неверный объект не создаётся и в каталог попасть не может.

## Каталог

- `add(item)`, `get(item_id)`, `remove(item_id)`
- `find_by_category(category)`, `find_by_name(query)` (без учёта регистра)
- `len(catalog)`, `for item in catalog`, `item_id in catalog`
- Порядок итерации: порядок добавления элементов.
- Дубликат ID запрещён, поиск по ID идёт через словарь.

## JSON

```json
{
  "format_version": 1,
  "items": [ ... ]
}
```

Если файл повреждён или версия не поддерживается, существующий каталог не изменяется.

## Исключения

`CatalogError` (базовое), `InvalidItemError`, `DuplicateIdError`, `ItemNotFoundError`,
`UnsupportedFormatVersionError`, `CorruptedFileError`.

## Запуск

```bash
python demo.py            # демонстрация
python -m unittest -v     # тесты
```

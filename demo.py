"""Демонстрация работы каталога медиатеки."""
import os
import tempfile

from media_catalog import (Catalog, MediaItem, CatalogError,
                           save_to_json, load_from_json)

catalog = Catalog()

print("--- Добавление ---")
items = [
    MediaItem("item-1", "Inception", "film", 2010, "Christopher Nolan", 148),
    MediaItem("item-2", "The Dark Side of the Moon", "music", 1973,
              "Pink Floyd", 43),
    MediaItem("item-3", "Interstellar", "film", 2014, "Christopher Nolan", 169),
]
for it in items:
    catalog.add(it)
print("Размер каталога:", len(catalog))

print("\n--- Ошибки (программа продолжает работу) ---")
try:
    MediaItem("item-4", "Bad", "film", 2030, "Nobody", 100)   # год из будущего
except CatalogError as e:
    print("Ошибка:", type(e).__name__, "-", e)

try:
    catalog.add(MediaItem("item-1", "Copy", "film", 2000, "X", 90))
except CatalogError as e:
    print("Ошибка:", type(e).__name__, "-", e)

try:
    catalog.remove("no-such-id")
except CatalogError as e:
    print("Ошибка:", type(e).__name__, "-", e)

print("\n--- Поиск ---")
print("get item-2:", catalog.get("item-2").title)
print("Фильмы:", [i.title for i in catalog.find_by_category("film")])
print("Поиск 'INTER':", [i.title for i in catalog.find_by_name("INTER")])
print("'item-3' in catalog:", "item-3" in catalog)

print("\n--- Итерация (порядок добавления) ---")
for it in catalog:
    print(it.item_id, it.title)

print("\n--- Сохранение и загрузка ---")
path = os.path.join(tempfile.gettempdir(), "media_demo.json")
save_to_json(catalog, path)
print("Сохранено в", path)

catalog.remove("item-1")
print("После удаления item-1 размер:", len(catalog))

load_from_json(catalog, path)
print("После загрузки размер:", len(catalog))

print("\n--- Повреждённый файл ---")
with open(path, "w", encoding="utf-8") as f:
    f.write('{"format_version": 2, "items": []}')
try:
    load_from_json(catalog, path)
except CatalogError as e:
    print("Ошибка:", type(e).__name__, "-", e)
print("Каталог не изменился, размер:", len(catalog))

print("\n--- Удаление ---")
catalog.remove("item-2")
print("Размер:", len(catalog))

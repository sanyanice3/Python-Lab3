"""Тесты каталога медиатеки. Запуск: python -m unittest -v"""
import json
import os
import tempfile
import unittest

from media_catalog import (Catalog, MediaItem, InvalidItemError,
                           DuplicateIdError, ItemNotFoundError,
                           UnsupportedFormatVersionError, CorruptedFileError,
                           CatalogError, save_to_json, load_from_json)


def make_item(item_id="item-1", title="Inception", category="film",
              year=2010, author="Nolan", duration=148):
    return MediaItem(item_id, title, category, year, author, duration)


class TestMediaItem(unittest.TestCase):
    def test_valid_item(self):
        item = make_item("item-7319")  # идентификатор из задания
        self.assertEqual(item.item_id, "item-7319")
        self.assertEqual(item.title, "Inception")

    def test_invalid_items(self):
        with self.assertRaises(InvalidItemError):
            make_item(item_id="")
        with self.assertRaises(InvalidItemError):
            make_item(title="   ")
        with self.assertRaises(InvalidItemError):
            make_item(category="book")
        with self.assertRaises(InvalidItemError):
            make_item(year=3000)
        with self.assertRaises(InvalidItemError):
            make_item(year="2010")
        with self.assertRaises(InvalidItemError):
            make_item(author="")
        with self.assertRaises(InvalidItemError):
            make_item(duration=0)

    def test_catalog_error_is_base(self):
        with self.assertRaises(CatalogError):
            make_item(year=1)


class TestCatalog(unittest.TestCase):
    def test_add_get_remove(self):
        c = Catalog()
        item = make_item("item-7319")
        c.add(item)
        self.assertEqual(len(c), 1)
        self.assertIn("item-7319", c)
        self.assertIs(c.get("item-7319"), item)
        c.remove("item-7319")
        self.assertEqual(len(c), 0)
        self.assertNotIn("item-7319", c)

    def test_get_missing(self):
        with self.assertRaises(ItemNotFoundError):
            Catalog().get("nope")

    def test_remove_missing(self):
        with self.assertRaises(ItemNotFoundError):
            Catalog().remove("nope")

    def test_duplicate_id(self):
        c = Catalog()
        c.add(make_item("a"))
        with self.assertRaises(DuplicateIdError):
            c.add(make_item("a", title="Other"))
        self.assertEqual(len(c), 1)

    def test_add_not_item(self):
        with self.assertRaises(InvalidItemError):
            Catalog().add({"item_id": "x"})

    def test_find_by_category(self):
        c = Catalog()
        c.add(make_item("1", category="film"))
        c.add(make_item("2", category="music"))
        c.add(make_item("3", category="film"))
        self.assertEqual([i.item_id for i in c.find_by_category("film")],
                         ["1", "3"])
        self.assertEqual(c.find_by_category("podcast"), [])

    def test_find_by_name_case_insensitive(self):
        c = Catalog()
        c.add(make_item("1", title="Interstellar"))
        c.add(make_item("2", title="Inception"))
        self.assertEqual([i.item_id for i in c.find_by_name("INTER")], ["1"])
        self.assertEqual(len(c.find_by_name("in")), 2)
        self.assertEqual(c.find_by_name("zzz"), [])

    def test_search_returns_copy(self):
        c = Catalog()
        c.add(make_item("1"))
        result = c.find_by_category("film")
        result.clear()
        self.assertEqual(len(c.find_by_category("film")), 1)

    def test_iteration_order(self):
        c = Catalog()
        for i in ["c", "a", "b"]:
            c.add(make_item(i))
        self.assertEqual([i.item_id for i in c], ["c", "a", "b"])
        c.remove("a")
        self.assertEqual([i.item_id for i in c], ["c", "b"])


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "catalog.json")

    def tearDown(self):
        self.dir.cleanup()

    def write(self, text):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_round_trip(self):
        c = Catalog()
        c.add(make_item("item-7319", title="Тест"))
        c.add(make_item("2", category="music", title="Album"))
        save_to_json(c, self.path)

        with open(self.path, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["format_version"], 1)

        loaded = Catalog()
        load_from_json(loaded, self.path)
        self.assertEqual(list(loaded), list(c))

    def test_broken_json(self):
        self.write("{ not json")
        with self.assertRaises(CorruptedFileError):
            load_from_json(Catalog(), self.path)

    def test_wrong_structure(self):
        for text in ['[]', '{}', '{"format_version": 1}',
                     '{"format_version": 1, "items": 5}',
                     '{"format_version": 1, "items": [5]}',
                     '{"format_version": 1, "items": [{"item_id": "x"}]}']:
            self.write(text)
            with self.assertRaises(CorruptedFileError, msg=text):
                load_from_json(Catalog(), self.path)

    def test_unsupported_version(self):
        self.write('{"format_version": 2, "items": []}')
        with self.assertRaises(UnsupportedFormatVersionError):
            load_from_json(Catalog(), self.path)

    def test_no_partial_change_after_error(self):
        c = Catalog()
        c.add(make_item("old-1"))
        c.add(make_item("old-2"))
        before = list(c)

        good = make_item("new-1").to_dict()
        bad = make_item("new-2").to_dict()
        bad["year"] = 3000  # нарушает инвариант
        cases = [
            json.dumps({"format_version": 1, "items": [good, bad]}),
            json.dumps({"format_version": 1, "items": [good, good]}),  # дубль
            json.dumps({"format_version": 5, "items": [good]}),
            "{ broken",
        ]
        for text in cases:
            self.write(text)
            with self.assertRaises(CatalogError):
                load_from_json(c, self.path)
            self.assertEqual(list(c), before)


if __name__ == "__main__":
    unittest.main()

from pathlib import Path
import tempfile
import unittest

from chapter_catalogue import add_chapters, chapter_description

RECORD = {"id":"O-01", "title":"Старт", "area":"O", "step":"Ступень 1. Вводная", "needs":[], "visual":""}
FIXTURE = """---
id: O-99
title: "Проверка: личное дополнение"
область: "Ориентация"
ступень: 1
длительность: 25
нужно_до: [O-01]
открывает: []
следующий_урок: null
статус_источников: "Учебная фикстура"
проверен: false
теги: [Тренировка, Письмо]
---

# Проверка: личное дополнение

В этой главе проверяется морфографияинварианта как уникальный поисковый маркер.

> [!summary] Коротко
> Это технический пример для проверки сборки.

## Контекст

Связь с [[O-01]].

## Карточки для повторения

- Что проверяем? :: Добавление личной главы.
"""

class Additions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "Ориентация" / "главы"
        self.folder.mkdir(parents=True)
        self.paths = {"O-01": self.folder/"O-01.md"}
        self.records = {"O-01": RECORD.copy()}
        self.areas = {"O":"Ориентация (круг 1)"}

    def write(self, id="O-99", text=FIXTURE, folder=None):
        path = (folder or self.folder) / (id+".md")
        path.write_text(text, encoding="utf-8")
        self.paths[id] = path

    def load(self):
        add_chapters(self.records, self.areas, self.paths)

    def test_reads_extension_without_rewriting_plan(self):
        self.write()
        self.load()
        self.assertEqual(self.records["O-01"], RECORD)
        ext=self.records["O-99"]
        self.assertTrue(ext["extra"])
        self.assertEqual((ext["title"], ext["step"], ext["needs"]),
                         ("Проверка: личное дополнение","Ступень 1. Вводная",["O-01"]))

    def test_obsidian_block_lists_and_single_quoted_strings(self):
        self.write(text=FIXTURE.replace("теги: [Тренировка, Письмо]", "теги:\n  - Тренировка\n  - Письмо")
                       .replace("нужно_до: [O-01]", "нужно_до:\n- 'O-01'"))
        self.load()
        self.assertEqual(self.records["O-99"]["needs"],["O-01"])

    def test_requires_existing_stage_and_folder(self):
        self.write(text=FIXTURE.replace("ступень: 1", "ступень: 25"))
        with self.assertRaisesRegex(ValueError,"existing stage"):
            self.load()

    def test_unknown_links_are_errors(self):
        self.write(text=FIXTURE.replace("[[O-01]]", "[[O-78]]"))
        with self.assertRaisesRegex(ValueError,"unknown chapter link: O-78"):
            self.load()

    def test_forward_references_and_cycles(self):
        self.write(text=FIXTURE.replace("нужно_до: [O-01]", "нужно_до: [O-98]"))
        other=FIXTURE.replace("O-99", "O-98")
        self.write("O-98", other)
        self.load()
        self.assertEqual(self.records["O-99"]["needs"],["O-98"])
        self.records={"O-01":RECORD.copy()}
        self.write("O-98", other.replace("нужно_до: [O-01]", "нужно_до: [O-99]"))
        with self.assertRaisesRegex(ValueError,"circular prerequisite"):
            self.load()

    def test_bad_front_matter_and_incorrect_folder(self):
        self.write(text=FIXTURE.replace("проверен: false","проверен: maybe"))
        with self.assertRaisesRegex(ValueError,"must be true or false"):
            self.load()
        folder=self.folder.parent/"unrelated"
        folder.mkdir()
        self.write(folder=folder)
        with self.assertRaisesRegex(ValueError,"existing area"):
            self.load()

    def test_duplicate_fields_and_mistyped_filename(self):
        self.write(text=FIXTURE.replace("id: O-99", "id: O-99\nid: O-99"))
        with self.assertRaisesRegex(ValueError,"unique"):
            self.load()
        self.paths.pop("O-99")
        self.write(id="O-98")
        with self.assertRaisesRegex(ValueError,"filename"):
            self.load()


class ReaderDescriptions(unittest.TestCase):
    def test_authored_text_keeps_quotation_marks(self):
        value = chapter_description('title: Другое\ndescription: "Как читать «Коротко» и различать тезис & пример?"', "O-01")
        self.assertEqual(value, "Как читать «Коротко» и различать тезис & пример?")

    def test_missing_and_empty_allow_fallback(self):
        self.assertEqual(chapter_description('title: Другое', "O-01"), "")
        self.assertEqual(chapter_description('description:', "O-01"), "")

    def test_unclosed_and_nontext_values_are_not_silently_rendered(self):
        for value in ('description: "не закрыто', 'description: >-'):
            with self.assertRaisesRegex(ValueError, "O-01"):
                chapter_description(value, "O-01")

if __name__=="__main__":
    unittest.main()

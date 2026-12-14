from pathlib import Path
import re
import tempfile
import unittest

from check_lesson import VAULT, O10_GRAPHS, catalogue, inspect, practice_errors, theory_word_count


class BenchmarkVisualExceptionTests(unittest.TestCase):
    def setUp(self):
        self.topics = catalogue()
        self.chapter = next(VAULT.glob("01_*/*/главы/O-10.md"))
        self.markdown = self.chapter.read_text(encoding="utf-8")

    def inspect_sample(self, id, markdown):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            for name in O10_GRAPHS:
                (folder / name).write_bytes((self.chapter.parent / name).read_bytes())
            (folder / "example.svg").write_text("<svg/>", encoding="utf-8")
            sample = folder / (id + ".md")
            sample.write_text(markdown, encoding="utf-8")
            return inspect(id, *self.topics[id], sample, self.topics, self.topics)

    def test_exact_benchmark_keeps_visual_count_and_explanation(self):
        row = self.inspect_sample("O-10", self.markdown)
        self.assertEqual(row["figures"], 8)
        self.assertIn("five benchmark graphs", row["visual_exception"])
        self.assertNotIn("check-visuals", row["issues"])

    def test_prompt_word_ceiling_and_bounded_benchmark(self):
        benchmark = self.inspect_sample("O-10", self.markdown)
        self.assertNotIn("above-prompt-length", benchmark["issues"])
        ordinary_short = self.markdown.replace("id: O-10", "id: O-09", 1)
        self.assertIn("above-prompt-length", self.inspect_sample("O-09", ordinary_short)["issues"])
        excessive = self.markdown + "\n" + "слово " * (7501 - benchmark["words"])
        self.assertIn("above-prompt-length", self.inspect_sample("O-10", excessive)["issues"])
        main_lesson = excessive.replace("id: O-10", "id: H-01", 1)
        at_limit = main_lesson.removesuffix("слово ")
        self.assertNotIn("above-prompt-length", self.inspect_sample("H-01", at_limit)["issues"])
        self.assertIn("above-prompt-length", self.inspect_sample("H-01", main_lesson)["issues"])

    def test_extra_or_substituted_image_must_be_reviewed(self):
        for changed in (
            self.markdown + "\n![Another image](example.svg)\n",
            self.markdown.replace(O10_GRAPHS[0], "example.svg"),
            self.markdown.replace("*Схема 3.", "*Иллюстрация 3."),
        ):
            row = self.inspect_sample("O-10", changed)
            self.assertEqual(row["visual_exception"], "")
            self.assertIn("check-visuals", row["issues"])

    def test_missing_or_empty_discovery_metadata(self):
        for key, empty in (("теги", "[]"), ("статус_источников", '""')):
            pattern = rf"(?m)^{key}:.*\n"
            absent = re.sub(pattern, "", self.markdown, count=1)
            self.assertIn("missing-field:" + key, self.inspect_sample("O-10", absent)["issues"])
            removed = re.sub(pattern, key + ": " + empty + "\n", self.markdown, count=1)
            self.assertIn("invalid-field:" + key, self.inspect_sample("O-10", removed)["issues"])
        flags = self.inspect_sample("O-10", self.markdown)["issues"]
        self.assertNotIn("invalid-field:теги", flags)
        self.assertNotIn("invalid-field:статус_источников", flags)

    def test_review_card_count_matches_master_prompt(self):
        chapter = self.inspect_sample("O-10", self.markdown)
        self.assertEqual(chapter["cards"], 10)
        self.assertNotIn("check-cards", chapter["issues"])
        add_card = "\n- Как проверить учебный случай? :: Повторно собрать исходные данные.\n"
        expanded = self.inspect_sample("O-10", self.markdown + add_card)
        self.assertEqual(expanded["cards"], 11)
        self.assertIn("check-cards", expanded["issues"])

    def test_hidden_comment_does_not_change_metrics(self):
        base = self.inspect_sample("O-10", self.markdown)
        modified = self.markdown + "\n<!-- " + "добавленное слово " * 120 + "\n**Задание 21.**\n-->\n"
        checked = self.inspect_sample("O-10", modified)
        for key in ("words", "tasks", "summary_points", "issues"):
            self.assertEqual(checked[key], base[key])

    def test_review_report_has_text_and_is_the_final_section(self):
        benchmark = self.inspect_sample("O-10", self.markdown)
        self.assertNotIn("review-report-not-final", benchmark["editorial_issues"])
        self.assertNotIn("review-report-empty", benchmark["editorial_issues"])
        after_report = self.markdown + "\n## Источники\n\nЕщё один раздел.\n"
        self.assertIn("review-report-not-final", self.inspect_sample("O-10", after_report)["editorial_issues"])
        empty_report = self.markdown.split("## Отчёт о проверке", 1)[0] + "## Отчёт о проверке\n"
        self.assertIn("review-report-empty", self.inspect_sample("O-10", empty_report)["editorial_issues"])

    def test_summary_is_scoped_to_its_own_section(self):
        base = self.inspect_sample("O-10", self.markdown)
        self.assertEqual(base["summary_points"], 10)
        altered = re.sub(r"(?ms)(^## Главное запомнить\n\n).*?(?=^## )",
                         r"\1Один слитный абзац.\n\n", self.markdown)
        flagged = self.inspect_sample("O-10", altered)
        self.assertEqual(flagged["summary_points"], 0)
        self.assertIn("summary-outside-8-10-points", flagged["editorial_issues"])

    def test_a_topic_link_must_not_claim_to_be_a_different_next_lesson(self):
        changed = self.markdown + "\n- Дальше по маршруту — [[E-02]].\n"
        self.assertIn("route-label-conflict:E-02", self.inspect_sample("O-10", changed)["issues"])
        related = changed.replace("Дальше по маршруту", "По связанной теме")
        self.assertNotIn("route-label-conflict:E-02", self.inspect_sample("O-10", related)["issues"])

    def test_faq_counts_questions_only_in_the_faq_section(self):
        base = self.inspect_sample("O-10", self.markdown)
        self.assertIn(base["faq_questions"], range(4, 7))
        changed = re.sub(r"(?ms)(^## Частые вопросы[^\n]*\n\n).*?(?=^## )",
                         r"\1**Почему так?** Учебный ответ.\n\n", self.markdown)
        changed += "\n**Вопрос вне раздела?** Не считается.\n\n<!--\n**Скрытый вопрос?** Тоже не считается.\n-->\n"
        report = self.inspect_sample("O-10", changed)
        self.assertEqual(report["faq_questions"], 1)
        self.assertIn("faq-outside-4-6-questions", report["editorial_issues"])

    def test_exception_does_not_transfer_to_other_lessons(self):
        row = self.inspect_sample("O-09", self.markdown.replace("id: O-10", "id: O-09", 1))
        self.assertEqual(row["figures"], 8)
        self.assertEqual(row["visual_exception"], "")
        self.assertIn("check-visuals", row["issues"])


class TheoryWordCountTests(unittest.TestCase):
    def test_only_explanation_before_practice_counts(self):
        body = """Начальная зацепка.

## Введение
Вводные слова.

## Ты узнаешь
Цели обучения.

## Откуда вопрос
Три слова теории.

## 3. Спор
Раздел с версиями.

## Где в мире сегодня
Пример для профессии.

## Разбор второго случая
Позднее объяснение.

## (4) Практика
Условие и решение.

## Дополнительное чтение
Этот текст после практики.
"""
        self.assertEqual(theory_word_count(body), 5)


class PracticePairTests(unittest.TestCase):
    def exercise(self, number, solution="> 5."):
        return f"**Задание {number}.** Условие задания.\n\n> [!success]- Разбор\n{solution}\n\n"

    def test_duplicate_task_is_flagged_even_with_twenty_solutions(self):
        body = "## Практика: 20 заданий\n\n" + "".join(self.exercise(n) for n in [*range(1,20),19])
        self.assertEqual(practice_errors(body), ["practice-numbering"])

    def test_each_task_has_its_own_nonempty_solution(self):
        body = "## Практика\n\n" + "".join(
            self.exercise(n, ">" if n==6 else "> 5.") for n in range(1,21))
        self.assertEqual(practice_errors(body), ["practice-empty-solution:6"])
        self.assertEqual(practice_errors(body.replace(">\n\n", "> 5.\n\n")), [])
        self.assertEqual(practice_errors(body.replace(">\n\n", "> 5.\n\n").replace(
            "**Задание 8.** Условие задания.", "**Задание 8.**", 1)), ["practice-empty-condition:8"])


if __name__ == "__main__":
    unittest.main()

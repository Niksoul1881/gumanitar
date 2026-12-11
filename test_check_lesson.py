from pathlib import Path
import re
import tempfile
import unittest

from check_lesson import VAULT, O10_GRAPHS, catalogue, inspect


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

    def test_exception_does_not_transfer_to_other_lessons(self):
        row = self.inspect_sample("O-09", self.markdown.replace("id: O-10", "id: O-09", 1))
        self.assertEqual(row["figures"], 8)
        self.assertEqual(row["visual_exception"], "")
        self.assertIn("check-visuals", row["issues"])


if __name__ == "__main__":
    unittest.main()

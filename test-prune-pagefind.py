"""Regression test for retention of active and recent generated search indexes."""
from pathlib import Path
import contextlib
import io
import subprocess
import tempfile
import unittest
from prune_pagefind import remove_old_indexes

class Retention(unittest.TestCase):
    def test_preview_retention_apply_and_unmanaged_paths(self):
        with tempfile.TemporaryDirectory() as work, contextlib.redirect_stdout(io.StringIO()):
            repo = Path(work)
            site = repo / "site"
            base = site / "pagefind"
            base.mkdir(parents=True)
            def git(*args):
                subprocess.run(
                    ["git", "-c", "user.name=Pagefind test", "-c", "user.email=pagefind@example.invalid", *args],
                    cwd=repo, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                )

            git("init")
            pointer = site / "pagefind-current.txt"
            catalogue = site / "catalogue.js"

            def write_catalogue(rev):
                catalogue.write_text(
                    f'window.CATALOGUE = {{"fullText":"pagefind/{rev}/pagefind.js"}};\n',
                    encoding="utf-8",
                )

            ids = [f"{i:012x}" for i in range(1,6)]
            for rev in ids:
                (base / rev).mkdir()
                (base / rev / "pagefind.js").write_text("export {};\n", encoding="ascii")
            for rev in ids[:3]:
                # A published catalogue may move ahead of the build pointer.
                if rev != ids[1]:
                    pointer.write_text(rev + "\n", encoding="ascii")
                write_catalogue(rev)
                git("add", "site/catalogue.js", "site/pagefind-current.txt")
                git("commit", "-m", rev)
            for name in ("notes", "abcdeffedcba"):
                (base / name).mkdir()
                (base / name / "keep.txt").write_text("not a generated index", encoding="ascii")

            pointer.write_text(ids[4] + "\n", encoding="ascii")
            stale = remove_old_indexes(site, ids[4], previous=ids[3], keep_recent=2)
            self.assertEqual(stale, [base / ids[0]])
            self.assertTrue(stale[0].is_dir())
            self.assertEqual(stale, remove_old_indexes(site, ids[4], previous=ids[3], keep_recent=2, apply=True))
            self.assertFalse(stale[0].exists())
            for rev in ids[1:]:
                self.assertTrue((base / rev / "pagefind.js").is_file())
            self.assertTrue((base / "notes" / "keep.txt").is_file())
            self.assertTrue((base / "abcdeffedcba" / "keep.txt").is_file())
            with self.assertRaises(ValueError):
                remove_old_indexes(site, "../" + ids[4], apply=True)

            # A build before the active catalogue is committed, and the same
            # build again after the commit, retain the same older revisions.
            before_commit = remove_old_indexes(site, ids[4], keep_recent=2)
            self.assertEqual(before_commit, [base / ids[3]])
            write_catalogue(ids[4])
            git("add", "site/catalogue.js", "site/pagefind-current.txt")
            git("commit", "-m", ids[4])
            after_commit = remove_old_indexes(site, ids[4], keep_recent=2, apply=True)
            self.assertEqual(after_commit, before_commit)
            self.assertTrue((base / ids[1] / "pagefind.js").is_file())
            self.assertTrue((base / ids[2] / "pagefind.js").is_file())
            self.assertTrue((base / ids[4] / "pagefind.js").is_file())

if __name__ == "__main__":
    unittest.main()

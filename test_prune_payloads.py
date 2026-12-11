"""Regression coverage for current and recent generated payload retention."""

from pathlib import Path
import contextlib
import io
import json
import subprocess
import tempfile
import unittest

from prune_payloads import KINDS, prune


class PayloadRetention(unittest.TestCase):
    def test_retains_current_catalogues_and_does_not_touch_other_assets(self):
        with tempfile.TemporaryDirectory() as work, contextlib.redirect_stdout(io.StringIO()):
            tree = Path(work).resolve()
            site = tree / "site"
            base = site / "data"
            base.mkdir(parents=True)
            index = site / "catalogue.js"

            def git(*args):
                subprocess.run(
                    ["git", "-c", "user.name=Retention Test", "-c", "user.email=retention@example.invalid", *args],
                    cwd=tree, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                )

            def catalogue(i):
                values = {kind: f"data/{kind}.{i:012x}.js" for kind in KINDS}
                for ref in values.values():
                    (site / ref).write_text("window.ENCYCLOPEDIA_DATA = {};\n", encoding="ascii")
                index.write_text(f"window.CATALOGUE = {json.dumps({'payloads': values})};\n", encoding="utf-8")
                return {site / ref for ref in values.values()}

            git("init")
            old = catalogue(1)
            git("add", "site")
            git("commit", "-m", "old")
            previous = set()
            for i in (2, 3):
                previous.update(catalogue(i))
                git("add", "site")
                git("commit", "-m", str(i))
            active = catalogue(4)
            # Other asset families and hand-authored files are not managed.
            preserved = {base / "areaChecks.000000000001.js", base / "review.preview.js"}
            for p in preserved:
                p.write_text("manual", encoding="ascii")

            self.assertEqual(set(prune(site, keep_recent=2)), old)
            self.assertTrue(all(p.exists() for p in old))
            self.assertEqual(prune(site, keep_recent=12, apply=True), [])
            self.assertTrue(all(p.exists() for p in old))
            self.assertEqual(set(prune(site, keep_recent=2, apply=True)), old)
            self.assertTrue(all(not p.exists() for p in old))
            self.assertTrue(all(p.exists() for p in (active | previous | preserved)))
            self.assertEqual(prune(site, keep_recent=2, apply=True), [])
            index.write_text("unexpected catalogue", encoding="utf-8")
            with self.assertRaises(ValueError):
                prune(site, keep_recent=2, apply=True)


if __name__ == "__main__":
    unittest.main()

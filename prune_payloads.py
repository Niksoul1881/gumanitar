"""Retain the active catalogue payloads and recent builds for open readers."""

import argparse
import json
import re
import subprocess
from pathlib import Path

RECENT = 12  # Match Pagefind's retained recent revisions.
KINDS = {"sources", "review", "glossary", "chartData"}
PATTERN = re.compile(r"data/(sources|review|glossary|chartData)\.[0-9a-f]{12}\.js\Z")
ROOT = Path(__file__).resolve().parent


def payloads(catalogue):
    prefix = "window.CATALOGUE = "
    catalogue = catalogue.strip()
    if not catalogue.startswith(prefix) or not catalogue.endswith(";"):
        raise ValueError("Unrecognised generated catalogue")
    value = json.loads(catalogue[len(prefix):-1]).get("payloads")
    if not isinstance(value, dict):
        raise ValueError("Generated catalogue does not declare payloads")
    result = set()
    for kind in KINDS & value.keys():
        ref = value[kind]
        match = PATTERN.fullmatch(ref) if isinstance(ref, str) else None
        if not match or match[1] != kind:
            raise ValueError(f"Unrecognised {kind} payload")
        result.add(ref)
    return frozenset(result)


def safe(path, parent):
    return (
        path.is_file()
        and not path.is_symlink()
        and not getattr(path, "is_junction", lambda: False)()
        and path.resolve(strict=True).parent == parent
    )


def prune(site, apply=False, keep_recent=RECENT):
    if keep_recent < 1:
        raise ValueError("Retain at least one previous catalogue")
    site = site.resolve(strict=True)
    data = site / "data"
    if (
        not data.is_dir()
        or data.is_symlink()
        or getattr(data, "is_junction", lambda: False)()
        or data.resolve(strict=True).parent != site
    ):
        raise ValueError("Invalid generated payload directory")

    active = payloads((site / "catalogue.js").read_text(encoding="utf-8"))
    if set(m[1] for ref in active if (m := PATTERN.fullmatch(ref))) != KINDS:
        raise ValueError("Active catalogue payload list is incomplete")
    if not all(safe(site / ref, data) for ref in active):
        raise ValueError("Active catalogue points to a missing or unmanaged payload")
    keep = set(active)
    recent = set()
    def git(*args):
        return subprocess.check_output(
            ["git", *args], cwd=site.parent, text=True, encoding="utf-8",
            stderr=subprocess.DEVNULL,
        )
    try:
        log = git("log", "-n", str(keep_recent * 5), "--format=%H", "--", "site/catalogue.js")
        for rev in log.splitlines():
            if len(recent) >= keep_recent:
                break
            catalogue = payloads(git("show", f"{rev}:site/catalogue.js"))
            if catalogue:
                recent.add(catalogue)
                keep.update(catalogue)
    except (OSError, ValueError, subprocess.CalledProcessError):
        print("Payload history unavailable; existing files unchanged.")
        return []
    if len(recent) < keep_recent:
        print("Not enough catalogue history; existing files unchanged.")
        return []

    stale = sorted(
        p for p in data.iterdir()
        if PATTERN.fullmatch("data/" + p.name)
        and "data/" + p.name not in keep
        and safe(p, data)
    )
    size = sum(p.stat().st_size for p in stale)
    if apply:
        for p in stale:
            if "data/" + p.name in keep or not safe(p, data):
                raise ValueError(f"Payload path changed after validation: {p}")
            p.unlink()
    print(f"Payload retention: {len(keep)} protected, {len(stale)} {'removed' if apply else 'stale'} ({size / 1048576:.1f} MiB).")
    return stale


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="remove verified superseded payloads")
    args = parser.parse_args()
    prune(ROOT / "site", apply=args.apply)

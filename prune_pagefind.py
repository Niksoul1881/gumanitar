"""Keep the active Pagefind index and recent revisions for already open readers."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
REVISION = re.compile(r"[0-9a-f]{12}\Z")
RECENT = 12

def eligible(path, index_root):
    """Only collect our generated bundles and refuse links or junctions."""
    return (
        REVISION.fullmatch(path.name)
        and path.is_dir()
        and not path.is_symlink()
        and not getattr(os.path, "isjunction", lambda _: False)(path)
        and path.resolve(strict=True).parent == index_root
        and (path / "pagefind.js").is_file()
    )

def remove_old_indexes(site, active, previous="", keep_recent=RECENT, apply=False):
    site = site.resolve(strict=True)
    index_root = site / "pagefind"
    if (
        not REVISION.fullmatch(active)
        or not index_root.is_dir()
        or index_root.is_symlink()
        or getattr(os.path, "isjunction", lambda _: False)(index_root)
        or index_root.resolve(strict=True).parent != site
        or not eligible(index_root / active, index_root)
    ):
        raise ValueError("Current Pagefind index is missing or not a local generated directory.")
    keep = {active}
    if REVISION.fullmatch(previous) and eligible(index_root / previous, index_root):
        keep.add(previous)
    # The current pointer and committed pointers define recency. Directory mtimes
    # are not meaningful after a clone, checkout, or restore.
    recent = set()
    try:
        log = subprocess.check_output(
            ["git", "log", "-n", str(keep_recent * 3), "--format=%H", "--", "site/pagefind-current.txt"],
            cwd=site.parent,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="ascii",
        ).splitlines()
        for commit in log:
            if len(recent) >= keep_recent:
                break
            ref = subprocess.check_output(
                ["git", "show", f"{commit}:site/pagefind-current.txt"],
                cwd=site.parent,
                stderr=subprocess.DEVNULL,
                text=True,
                encoding="ascii",
            ).strip()
            # The active index is already protected. Counting it here would
            # retire one additional older bundle as soon as the release is committed.
            if ref != active and REVISION.fullmatch(ref) and eligible(index_root / ref, index_root):
                recent.add(ref)
    except (OSError, ValueError, subprocess.CalledProcessError):
        print("Pagefind history unavailable; leaving existing indexes unchanged.")
        return []
    if not recent:
        print("No committed Pagefind pointers found; leaving existing indexes unchanged.")
        return []
    keep.update(recent)
    stale = sorted(
        path for path in index_root.iterdir()
        if path.name not in keep and eligible(path, index_root)
    )
    if apply:
        for path in stale:
            if not eligible(path, index_root) or path.name in keep:
                raise RuntimeError(f"Refusing to remove a changed Pagefind path: {path}")
            shutil.rmtree(path)
    print(f"Pagefind indexes: {len(keep)} kept, {len(stale)} {'removed' if apply else 'eligible for removal'}.")
    return stale

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="remove old generated index directories")
    args = parser.parse_args()
    site = ROOT / "site"
    current = (site / "pagefind-current.txt").read_text(encoding="ascii").strip()
    remove_old_indexes(site, current, apply=args.apply)

"""Index public lesson text with Pagefind without changing the displayed HTML."""
import hashlib
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from prune_pagefind import remove_old_indexes

VERSION = "1.6.0"
ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
catalogue = (SITE / "catalogue.js").read_text(encoding="utf-8")
data = json.loads(catalogue.removeprefix("window.CATALOGUE = ").strip().removesuffix(";"))
items = [r for r in data["records"] if r["id"] in data["chapters"]]
digest = hashlib.sha256()
digest.update(f"pagefind-{VERSION}-ru-v2\n".encode())

def lesson_body(markdown):
    blocks = []
    for line in markdown.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("![", "[^", "# ")) or "::" in stripped and stripped.startswith("- "):
            continue
        if re.fullmatch(r"[| :\-]+", stripped):
            continue
        stripped = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", stripped)
        stripped = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m[1].split("|")[-1], stripped)
        stripped = re.sub(r"^>\s*(?:\[![a-z]+\]-?\s*)?", "", stripped, flags=re.I)
        stripped = stripped.replace("**", "").strip("| ")
        if stripped.startswith("## "):
            blocks.append("<h2>"+escape(stripped[3:])+"</h2>")
        elif stripped.startswith("### "):
            blocks.append("<h3>"+escape(stripped[4:])+"</h3>")
        elif stripped:
            blocks.append("<p>"+escape(stripped)+"</p>")
    return "".join(blocks)

with tempfile.TemporaryDirectory(prefix="gumanitar-pagefind-") as target:
    scratch = Path(target)
    (scratch / "read").mkdir()
    for r in items:
        id = r["id"]
        chunk = (SITE / data["chapters"][id]).read_text(encoding="utf-8")
        markdown = json.loads(chunk.splitlines()[1].partition(" = ")[2].removesuffix(";"))
        title, area = escape(r["title"]), escape(r["area"], quote=True)
        status = escape(r["editorial"], quote=True)
        page = (f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>{title}</title></head>'
                f'<body><main data-pagefind-body data-area="{area}" data-status="{status}" '
                'data-pagefind-filter="area[data-area], status[data-status]">'
                f'<h1 data-pagefind-meta="title">{title}</h1>{lesson_body(markdown)}</main></body></html>')
        digest.update(id.encode()+b"\0"+page.encode()+b"\0")
        (scratch / "read" / f"{id}.html").write_text(page, encoding="utf-8")
    revision = digest.hexdigest()[:12]
    output = SITE / "pagefind" / revision
    if not (output / "pagefind.js").is_file():
        npx = shutil.which("npx.cmd") or shutil.which("npx")
        if not npx:
            raise SystemExit("Install Node.js with npx to build the search index.")
        subprocess.run([npx, "--yes", f"pagefind@{VERSION}", "--site", str(scratch),
                        "--output-path", str(output), "--force-language", "ru"], check=True, cwd=ROOT)
    for unused in ("pagefind-component-ui.css", "pagefind-component-ui.js", "pagefind-modular-ui.css",
                   "pagefind-modular-ui.js", "pagefind-ui.css", "pagefind-ui.js", "pagefind-highlight.js"):
        (output / unused).unlink(missing_ok=True)
    assert (output / "pagefind.js").is_file()
    pointer = SITE / "pagefind-current.txt"
    previous = pointer.read_text(encoding="ascii").strip() if pointer.is_file() else ""
    pointer.write_text(revision + "\n", encoding="ascii")
    remove_old_indexes(SITE, revision, previous, apply=True)
    print(f"Pagefind index {revision}: {len(items)} public lessons")

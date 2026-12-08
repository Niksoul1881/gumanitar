"""Render Mermaid blocks from lesson Markdown with the installed Chrome."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from diagram_pipeline import CLI_VERSION, diagrams, has_current_svg, validate_svg

root = Path(__file__).resolve().parent
vault = root / "vault/01_Области"
pending = [
    diagram for path in sorted(vault.rglob("*.md"))
    for _, diagram in diagrams(path, path.read_text(encoding="utf-8"))
    if not has_current_svg(diagram)
]
if not pending:
    print("Mermaid diagrams are current.")
    raise SystemExit(0)

chrome = os.environ.get("CHROME_PATH")
npx = shutil.which("npx.cmd") or shutil.which("npx")
if not chrome or not Path(chrome).is_file() or not npx:
    raise SystemExit("Set CHROME_PATH to local Chrome and install Node.js with npx.")
env = {**os.environ, "PUPPETEER_SKIP_DOWNLOAD": "true"}
with TemporaryDirectory(prefix="gumanitar-mermaid-") as target:
    scratch = Path(target)
    browser = scratch / "browser.json"
    browser.write_text(json.dumps({"executablePath": chrome}), encoding="utf-8")
    config = scratch / "mermaid.json"
    config.write_text(json.dumps({"securityLevel": "strict", "htmlLabels": False, "fontFamily": "Georgia", "flowchart": {"rankSpacing": 24, "nodeSpacing": 24}}), encoding="utf-8")
    for index, item in enumerate(pending):
        source, svg = scratch / f"diagram{index}.mmd", scratch / f"diagram{index}.svg"
        source.write_text(item.source, encoding="utf-8")
        subprocess.run(
            [npx, "--yes", f"@mermaid-js/mermaid-cli@{CLI_VERSION}", "-i", str(source),
             "-o", str(svg), "-p", str(browser), "-c", str(config), "-t", "neutral", "-b", "#f7f4ee"],
            check=True, env=env, cwd=root,
        )
        text = svg.read_text(encoding="utf-8").lstrip()
        validate_svg(text)
        item.file.write_text(item.marker + "\n" + text + "\n", encoding="utf-8")
        print(item.file.name)

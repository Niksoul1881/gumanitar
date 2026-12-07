from pathlib import Path
import json
import re

root = Path(__file__).resolve().parent
vault = root / "vault"
plan = (vault / "_служебное/01-OGLAVLENIE-v1.md").read_text(encoding="utf-8-sig")
records, areas, weeks = {}, {}, []
area, step = None, ""
for line in plan.splitlines():
    if m := re.match(r"^## \[([A-Z])\] (.+)$", line):
        area, label = m.groups()
        areas[area] = label
    if line.startswith("### "):
        step = line[4:]
    row = [x.strip() for x in line.strip("|").split("|")]
    if line.startswith("|") and len(row) == 4 and row[0].isdigit() and 1 <= int(row[0]) <= 12 and area is None:
        weeks.append({"week": int(row[0]), "main": row[1], "parallel": row[2], "practice": row[3]})
    if line.startswith("|") and len(row) == 4 and re.fullmatch(r"[A-Z]-\d+", row[0]):
        i, title, depends, visual = row
        if i in records or i[0] != area:
            raise ValueError(f"Invalid catalogue row: {i}")
        records[i] = {"id": i, "title": title, "area": area, "step": step,
                      "needs": re.findall(r"[A-Z]-\d+", depends), "visual": visual}
issues = [f"{i} → {dep}" for i, row in records.items() for dep in row["needs"] if dep not in records]
assert len(weeks) == 12 and len(areas) == 14 and len(records) == 324
chapters = {}
for path in (vault / "01_Области").rglob("*.md"):
    if path.stem not in records:
        raise ValueError(f"Unknown chapter: {path.name}")
    chapters[path.stem] = path.read_text(encoding="utf-8")
data = {"areas": areas, "chapters": chapters, "records": list(records.values()), "weeks": weeks}
(root/"site/catalogue.js").write_text("window.CATALOGUE = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
print(f"{len(records)} topics, {len(areas)} areas, {len(weeks)} weeks, {len(chapters)} drafts")
for issue in issues:
    print("Unresolved prerequisite:", issue)

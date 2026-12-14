from collections import Counter
from pathlib import Path
from datetime import date
from math import ceil, isfinite, pi, sin, cos
from html import escape
from struct import unpack
from urllib.parse import quote
import csv
import hashlib
import json
import re
from book_catalogue import book_catalogue
from reading_plan import PLAN_PATH, reading_plan_html
from diagram_pipeline import diagram_markdown
from chapter_catalogue import load_catalogue, chapter_description, _scalar

root = Path(__file__).resolve().parent
vault = root / "vault"
records, areas, weeks, chapter_paths = load_catalogue(vault)
issues = [f"{i} → {dep}" for i, row in records.items() for dep in row["needs"] if dep not in records]
next_in_area = {}
last_in_area = {}
for record in records.values():
    area, chapter = record["area"], record["id"]
    if area in last_in_area:
        next_in_area[last_in_area[area]] = chapter
    last_in_area[area] = chapter

quiz_block = re.compile(r"(?ms)^<!-- quiz:json[ \t]*\n(.*?)^-->[ \t]*(?:\n|$)")
quiz_types = {"Выбор", "Соответствие", "Последовательность"}

def extract_quiz(text, chapter):
    matches = list(quiz_block.finditer(text))
    if not matches and "<!-- quiz:json" not in text:
        return text, []
    if len(matches) != 1 or text.count("<!-- quiz:json") != 1:
        raise ValueError(f"{chapter}: expected one closed quiz:json block")
    if not re.search(r"(?m)^## (?:Практика|Тренажёр)(?::|\s|$)", text[:matches[0].start()]):
        raise ValueError(f"{chapter}: quiz requires a preceding practice section")
    quiz = json.loads(matches[0][1])
    def copy(value):
        return isinstance(value, str) and bool(value.strip()) and not re.search(r"\?{3,}", value)
    if not isinstance(quiz, list) or not 1 <= len(quiz) <= 16:
        raise ValueError(f"{chapter}: quiz must contain 1–16 exercises")
    for number, item in enumerate(quiz, 1):
        err = ValueError(f"{chapter}: invalid quiz exercise {number}")
        if (not isinstance(item, dict) or set(item) != {"type", "question", "items", "keys", "why"}
                or not copy(item["type"]) or item["type"] not in quiz_types
                or not copy(item["question"]) or not copy(item["why"])):
            raise err
        items, keys = item["items"], item["keys"]
        if not isinstance(items, list) or not isinstance(keys, list) or len(items) != len(keys):
            raise err
        if not (len(items) == 1 if item["type"] == "Выбор" else 2 <= len(items) <= 12):
            raise err
        for line, key in zip(items, keys):
            if (not isinstance(line, list) or len(line) != 2 or not copy(line[0])
                    or not isinstance(line[1], list) or not 2 <= len(line[1]) <= 12
                    or not all(copy(choice) for choice in line[1])
                    or len(set(line[1])) != len(line[1])
                    or type(key) is not int or not 0 <= key < len(line[1])):
                raise err
    return quiz_block.sub("", text), quiz

chapters = {}
chapter_quizzes = {}
lesson_descriptions = {}
cards = []
asset_sizes = {}
media_previews = {}
image_manifest = json.loads((vault / "_служебное/media-previews.json").read_text(encoding="utf-8"))
figure_chapters = {}
generated_figures = set()
assets = root / "site/assets"
assets.mkdir(exist_ok=True)
for path in chapter_paths.values():
    text = path.read_text(encoding="utf-8-sig")
    frontmatter = ""
    if text.startswith("---\n"):
        frontmatter, text = text[4:].split("\n---\n", 1)
    lesson_descriptions[path.stem] = chapter_description(frontmatter, path.stem)
    authored_next = re.search(r"(?m)^следующий_урок:[ \t]*([^\n]*)$", frontmatter)
    if authored_next:
        following = _scalar(authored_next[1].strip())
        if following in ("", "null", "~"):
            following = None
        elif following == path.stem or following not in records:
            raise ValueError(f"{path.stem}: invalid next lesson {following!r}")
        # Store only exceptions to the normal within-area order to keep first load small.
        if following != next_in_area.get(path.stem):
            records[path.stem]["readerNext"] = following
    text, quiz = extract_quiz(text, path.stem)
    text, rendered_diagrams = diagram_markdown(path, text)
    generated_figures.update(rendered_diagrams)
    if quiz:
        chapter_quizzes[path.stem] = quiz
    def flag(name):
        match = re.search(rf"^{re.escape(name)}:\s*(true|false)\s*(?:#.*)?$", frontmatter, re.M)
        return bool(match and match[1] == "true")
    checked = flag("проверен")
    compared = flag("сверен_с_текстом")
    if compared and not checked:
        raise ValueError(f"{path.stem}: source comparison requires the verified flag")
    records[path.stem]["editorial"] = "compared" if compared else "checked" if checked else "draft"
    records[path.stem]["sources"] = []
    reading_parts = re.split(r"(?m)^(?=## )", text)
    prose = "\n".join(part for part in reading_parts
                      if not re.match(r"^## (?:Практика|Тренажёр|Карточки|Вопросы для повторения|Отчёт)", part))
    prose = re.sub(r"https?://[^\s)]+", "", prose)
    word_count = len(re.findall(r"[А-Яа-яЁёA-Za-z]+(?:[-–][А-Яа-яЁёA-Za-z]+)*", prose))
    records[path.stem]["minutes"] = max(1, ceil(word_count / 210))
    chapters[path.stem] = text
    match = re.search(r"^## (?:Вопросы для повторения|Карточки для повторения)\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if match:
        for line in match[1].strip().splitlines():
            if line.startswith("- ") and " :: " in line:
                question, answer = line[2:].split(" :: ", 1)
                cards.append({"chapter": path.stem, "question": question, "answer": answer})
    for name in re.findall(r"!\[[^\]]+\]\(([A-Z]-\d+(?:(?:-mmd\d+|-fig\d+-[a-z0-9]+(?:-[a-z0-9]+)*(?:-[a-z0-9]+)*(?:-[a-z0-9]+)*(?:-[a-z0-9]+)*)?\.svg|-[a-z0-9]+\.png))\)", text):
        figure_chapters.setdefault(name, set()).add(path.stem)
        raw_image = (path.parent / name).read_bytes()
        destination = assets / name
        if not destination.is_file() or destination.read_bytes() != raw_image:
            destination.write_bytes(raw_image)
        if name.endswith(".png"):
            assert raw_image[:8] == b"\x89PNG\r\n\x1a\n"
            asset_sizes[name] = unpack(">II", raw_image[16:24])
            preview = image_manifest.get(name)
            if not preview or preview["original"] != hashlib.sha256(raw_image).hexdigest():
                raise ValueError(f"{name}: WebP previews are missing or stale; run python -B build-media.py")
            variants = preview["variants"]
            widths = [v["width"] for v in variants]
            if not widths or widths != sorted(set(widths)) or widths[-1] != asset_sizes[name][0]:
                raise ValueError(f"{name}: invalid WebP preview widths")
            for variant in variants:
                pattern = re.escape(Path(name).stem) + r"-[0-9a-f]{12}-" + str(variant["width"]) + r"\.webp"
                if not re.fullmatch(pattern, variant["file"]):
                    raise ValueError(f"{name}: invalid WebP preview filename")
                encoded = (assets / variant["file"]).read_bytes()
                if encoded[:4] != b"RIFF" or encoded[8:12] != b"WEBP" or hashlib.sha256(encoded).hexdigest() != variant["sha256"]:
                    raise ValueError(f"{name}: damaged WebP preview")
            media_previews[name] = [{"file": v["file"], "width": v["width"]} for v in variants]
        else:
            tag = re.search(rb"<svg\b[^>]+>", raw_image)[0]
            box = re.search(rb"""\bviewBox\s*=\s*['"]([^'"]+)['"]""", tag, re.I)
            explicit = [re.search(rb"\b"+key+rb"""\s*=\s*['"](\d+(?:\.\d+)?)(?:px)?['"]""", tag) for key in (b"width", b"height")]
            if box:
                sizes = re.split(rb"[\s,]+", box[1].strip())[-2:]
                asset_sizes[name] = tuple(max(1, round(float(x))) for x in sizes)
            elif all(explicit):
                asset_sizes[name] = tuple(max(1, round(float(x[1]))) for x in explicit)
sources = json.loads((vault / "_служебное/sources.json").read_text(encoding="utf-8"))
registered = set()
source_ids = set()
covered = set()
for source in sources:
    url = source["url"]
    if not url.startswith("https://") or url in registered:
        raise ValueError(f"Invalid or duplicate source URL: {url}")
    registered.add(url)
    if source["id"] in source_ids:
        raise ValueError(f"Duplicate source ID: {source['id']}")
    source_ids.add(source["id"])
    for chapter, note in source["coverage"].items():
        if chapter not in chapters or f"]({url})" not in chapters[chapter] or not note.strip():
            raise ValueError(f"Unverified coverage link: {source['id']} -> {chapter}")
        covered.add((chapter, url))
        records[chapter]["sources"].append(source["id"])
for chapter, content in chapters.items():
    for url in re.findall(r"\]\((https://[^)]+)\)", content):
        if (chapter, url) not in covered:
            raise ValueError(f"Missing coverage note: {chapter} -> {url}")
assessment = (vault / "06_Практика/Неделя-12.md").read_text(encoding="utf-8")
timeline = json.loads((vault / "_служебное/timeline.json").read_text(encoding="utf-8"))
source_by_id = {source["id"]: source for source in sources}
assert timeline == sorted(timeline, key=lambda event: event["year"])
for event in timeline:
    assert event["chapter"] in chapters
    assert event["chapter"] in source_by_id[event["source"]]["coverage"]
glossary_path = vault / "08_Словарь/Словарь.md"
glossary_text = glossary_path.read_text(encoding="utf-8")
terms = []
for id, title, en, area, definition, example, links in re.findall(
        r"^## (T-\d+) · (.+)\n\n- EN: (.+)\n- Область: (.+)\n- Определение: (.+)\n- Пример: (.+)$"
        r"(?:\n- Главы: (.*))?", glossary_text, re.M):
    references = []
    for link in links.split(", ") if links else ():
        match = re.fullmatch(r"\[([A-Z]-\d+)\]\(<([^>]+)>\)", link)
        if not match:
            raise ValueError(f"{id}: invalid glossary chapter link {link!r}")
        chapter, relative = match.groups()
        if (chapter not in chapters or chapter in references
                or (glossary_path.parent / relative).resolve() != chapter_paths[chapter].resolve()):
            raise ValueError(f"{id}: glossary chapter link does not resolve to {chapter}")
        references.append(chapter)
    terms.append({"id": id, "title": title, "en": en, "area": area, "definition": definition,
                  "example": example, "chapters": references})
term_ids = {t["id"]: t for t in terms}
assert len(terms) == len(term_ids) == 361
for id, content in chapters.items():
    for key, title in set(re.findall(r"\[\[Словарь#(T-\d+) · ([^|\]]+)\|[^\]]+\]\]", content)):
        assert term_ids[key]["title"] == title, (id, key, title)
        if id not in term_ids[key]["chapters"]:
            term_ids[key]["chapters"].append(id)
charts = json.loads((vault / "_служебное/charts.json").read_text(encoding="utf-8"))
chart_snapshots = json.loads((vault / "_служебное/chart-snapshots.json").read_text(encoding="utf-8"))
chart_lineage = {}
for id, chart in charts.items():
    chapter = chart.get("chapter", id)
    assert f"]({id}.svg)" in chapters[chapter]
    period = chart.get("period", "year")
    if chart.get("scope") is not None:
        assert chart["scope"] == "lesson" and chart.get("chapter") in chapters

    assert period in {"year", "month", "day", "category"}
    dataset, = (vault / "01_Области").rglob(chart["file"])
    raw = dataset.read_text(encoding="utf-8")
    snapshot = chart_snapshots.get(chart["file"])
    if (snapshot and snapshot["path"] == dataset.relative_to(root).as_posix()
            and snapshot["sha256"] == hashlib.sha256(raw.encode("utf-8")).hexdigest()
            and re.fullmatch(r"[a-f0-9]{40}", snapshot["commit"])):
        # Record the checked-in bytes, not a purported provider download date.
        recorded = date.fromisoformat(snapshot["recorded"]).isoformat()
        chart_lineage[id] = {
            "recorded": recorded,
            "url": ("https://github.com/Niksoul1881/gumanitar/blob/"
                    + snapshot["commit"] + "/" + quote(snapshot["path"])),
        }
        if snapshot.get("retrieved"):
            chart_lineage[id]["retrieved"] = date.fromisoformat(snapshot["retrieved"]).isoformat()
    fields, *values = list(csv.reader(raw.splitlines()))
    if period in {"month", "day", "category"}:
        assert fields[0] == chart.pop("axis",period) and len(fields) == len(set(fields))
        assert not chart.get("series") and not chart.get("breaks")
        cols = [fields.index(name) for name in chart.pop("columns")]
        assert cols and len(cols) == len(set(cols)) == len(chart["labels"]) and 0 not in cols
        assert len(values) >= 2 and all(len(row) == len(fields) for row in values)
        if period == "category":
            assert chart["scope"] == "lesson" and chart.get("axisLabel")
            codes = [row[0].strip() for row in values]
            assert all(codes) and len(codes) == len(set(codes)), chart["file"]
            names = chart.pop("categoryNames", {})
            if names:
                assert set(names) == set(codes) and len(set(names.values())) == len(codes)
                assert all(isinstance(value, str) and value.strip() for value in names.values())
            chart["categories"] = [names.get(code, code) for code in codes]
            axis = range(len(codes))
            if chart.get("bounds"):
                assert chart["bounds"][0] <= 0 <= chart["bounds"][1]
        else:
            axis_format = (r"[1-9][0-9]{3}-(?:0[1-9]|1[0-2])(?:-01)?" if period == "month"
                           else r"[1-9][0-9]{3}-(?:0[1-9]|1[0-2])-[0-9]{2}")
            assert all(re.fullmatch(axis_format, row[0]) for row in values), chart["file"]
            axis_days = (date.fromisoformat(row[0] if len(row[0])==10 else row[0]+"-01") for row in values)
            axis = [day.year*12+day.month-1 if period=="month" else (day-date(1970,1,1)).days for day in axis_days]
        chart["columnIndices"] = cols
        chart["rows"] = [[key, *(float(row[i]) if row[i].strip() else None for i in cols)]
                         for key,row in zip(axis,values)]
        assert sum(any(value is not None for value in row[1:]) for row in chart["rows"]) >= 2
        assert all(any(row[i] is not None for row in chart["rows"]) for i in range(1,len(cols)+1))
    elif series := chart.get("series"):
        assert fields[:2] == ["country", "year"] and len(fields) == 3
        assert len(series) == len(chart["labels"]) and len(set(series)) == len(series)
        grid = {}
        for country, year, value in values:
            assert country in series
            row = grid.setdefault(int(year), {})
            assert country not in row
            row[country] = float(value)
        assert len(grid) >= 2 and all(set(row) == set(series) for row in grid.values())
        chart["rows"] = [[year, *(row[country] for country in series)] for year, row in sorted(grid.items())]
    else:
        assert fields[0] == "year" and len(fields) == len(chart["labels"]) + 1
        assert len(values) >= 2 and all(len(row) == len(fields) for row in values)
        chart["rows"] = [[int(year), *(float(n) if n.strip() else None for n in numbers)] for year, *numbers in values]
        assert all(any(value is not None for value in row[1:]) for row in chart["rows"])
        assert all(any(row[i] is not None for row in chart["rows"]) for i in range(1, len(fields)))
    points = [n for row in chart["rows"] for n in row[1:] if n is not None]
    if bounds := chart.get("bounds"):
        low, high = bounds
        assert isfinite(low) and isfinite(high) and low < high
        assert all(low <= number <= high for number in points)
    assert all(map(isfinite, points))
    years = [row[0] for row in chart["rows"]]
    assert years == sorted(set(years))
    if breaks := chart.get("breaks"):
        assert isinstance(breaks, list) and all(type(year) is int for year in breaks)
        assert breaks == sorted(set(breaks)) and all(year in years[1:] for year in breaks)
    for src in chart["sources"]:
        assert chapter in source_by_id[src]["coverage"]
    # Keep the original downloadable CSV as the only copy of each dataset.
    chart["raw"] = raw
    del chart["rows"]

figure_credits = json.loads((vault / "_служебное/figure-credits.json").read_text(encoding="utf-8"))
for name, credit in figure_credits.items():
    if (name not in figure_chapters or credit["kind"] not in {"scheme", "capture", "reproduction", "illustrative", "data-figure"}
            or not credit["credit"] or not credit["url"].startswith("https://")
            or credit["kind"] == "reproduction" and not credit.get("license")):
        raise ValueError(f"Unverified or unused figure credit: {name}")
    rights_url = credit.get("rightsUrl")
    if rights_url is not None and (not isinstance(rights_url, str) or not rights_url.startswith("https://")
                                   or not credit.get("license")):
        raise ValueError(f"Invalid rights evidence: {name}")
    if "rightsScope" in credit and (credit["rightsScope"] != "source-only" or not rights_url):
        raise ValueError(f"Invalid rights scope: {name}")
    references = credit.get("references", [])
    if not isinstance(references, list) or any(
        not isinstance(ref, dict) or not isinstance(ref.get("label"), str) or not ref["label"].strip()
        or not isinstance(ref.get("url"), str) or not ref["url"].startswith("https://")
        for ref in references
    ):
        raise ValueError(f"Invalid source references for figure: {name}")
with (root / "figure-inventory.csv").open("w", encoding="utf-8", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["asset", "chapters", "provenance", "credit", "source", "license", "rights_url", "rights_status"])
    for name in sorted(figure_chapters):
        credit = figure_credits.get(name, {})
        chart = charts.get(name.removesuffix(".svg"), {}) if name.endswith(".svg") else {}
        kind = credit.get("kind") or ("data-chart" if chart else "mermaid" if name in generated_figures else "needs-review")
        source = credit.get("url") or " ".join(
            source_by_id[source_id]["url"] for source_id in chart.get("sources", []))
        rights_url = credit.get("rightsUrl", "")
        if kind == "data-figure" and re.match(r"^https://creativecommons\.org/(?:licenses|publicdomain)/", source, re.I):
            rights_url = rights_url or source
            source = " ".join(f"read/{chapter}.html" for chapter in sorted(figure_chapters[name]))
        license_text = credit.get("license", "")
        inherited = "как у главы" in license_text.casefold()
        specific_part = bool(re.search(r"natural earth|public domain|общественное достояние|open government licence",
                                       license_text, re.I))
        source_only = credit.get("rightsScope") == "source-only"
        partial = source_only or (inherited and specific_part) or "условия для цифровой копии не указаны" in license_text
        rights_status = "partial" if partial else "specified" if license_text and not inherited else "not-recorded"
        writer.writerow([name, " ".join(sorted(figure_chapters[name])), kind, credit.get("credit", ""), source,
                         license_text if rights_status != "not-recorded" else "", rights_url, rights_status])
lesson_dir = root / "site/lessons"
lesson_dir.mkdir(exist_ok=True)
lesson_index = {}
figures_by_lesson = {}
for name, lesson_ids in figure_chapters.items():
    info = {"size": asset_sizes[name]}
    if name in media_previews:
        info["variants"] = media_previews[name]
    if name in figure_credits:
        info["credit"] = figure_credits[name]
    if name.endswith(".svg") and (plot := charts.get(name.removesuffix(".svg"))) and plot.get("scope") == "lesson":
        assert set(lesson_ids) == {plot["chapter"]}
        info["chart"] = {key: value for key, value in plot.items() if key not in {"raw", "scope"}}
    if name in generated_figures:
        info["mermaid"] = True
    for lesson_id in sorted(lesson_ids):
        figures_by_lesson.setdefault(lesson_id, {})[name] = info
for id, text in chapters.items():
    quiz = chapter_quizzes.get(id)
    representation = json.dumps(quiz, ensure_ascii=False) if quiz else ""
    figures = json.dumps(figures_by_lesson[id], ensure_ascii=False, sort_keys=True, separators=(",", ":")) if id in figures_by_lesson else ""
    identity = text + ("\0quiz:json\0" + representation if quiz else "")
    if figures:
        identity += "\0figures:json\0" + figures
    revision = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:12]
    name = f"{id}.{revision}.js"
    lesson_index[id] = f"lessons/{name}"
    body = "window.LESSONS ||= {};\nwindow.LESSONS[" + json.dumps(id) + "] = " + json.dumps(text, ensure_ascii=False) + ";\n"
    if quiz:
        body += "window.LESSON_QUIZZES ||= {};\nwindow.LESSON_QUIZZES[" + json.dumps(id) + "] = " + representation + ";\n"
    if figures:
        body += "window.LESSON_FIGURES ||= {};\nwindow.LESSON_FIGURES[" + json.dumps(id) + "] = " + figures + ";\n"
    (lesson_dir / name).write_text(body, encoding="utf-8")
payload_dir = root / "site/data"
payload_dir.mkdir(exist_ok=True)
def write_payload(kind, value):
    body = json.dumps(value, ensure_ascii=False)
    revision = hashlib.sha256(body.encode("utf-8")).hexdigest()[:12]
    name = f"{kind}.{revision}.js"
    (payload_dir / name).write_text(
        f'window.ENCYCLOPEDIA_DATA ||= {{}};\nwindow.ENCYCLOPEDIA_DATA[{json.dumps(kind)}] = {body};\n',
        encoding="utf-8",
    )
    return f"data/{name}"

payloads = {"review": write_payload("review", cards), "sources": write_payload("sources", sources),
            "glossary": write_payload("glossary", terms),
            "chartData": write_payload("chartData", [[id, chart.pop("raw"), chart_lineage.get(id),
                                                    [source_by_id[src]["title"] for src in chart["sources"]]]
                                                   for id, chart in charts.items()])}
term_index = [{k: t[k] for k in ("id", "title", "en", "area")} for t in terms]
books = book_catalogue(source_by_id, areas, records)
payloads["books"] = write_payload("books", books)
debates = json.loads((vault / "_служебное/debates.json").read_text(encoding="utf-8"))
assert len({d["id"] for d in debates}) == len(debates)
for debate in debates:
    chapter = debate["chapter"]
    assert chapter in chapters and len(debate["versions"]) >= 2
    for version in debate["versions"]:
        assert version["sources"]
        assert all(chapter in source_by_id[id]["coverage"] for id in version["sources"])
debate_index = [{k: d[k] for k in ("id", "chapter", "question")} for d in debates]
payloads["debates"] = write_payload("debates", debates)
people = json.loads((vault / "_служебное/people.json").read_text(encoding="utf-8"))
assert len({person["id"] for person in people}) == len(people)
for person in people:
    evidence = {chapter for id in person["sources"] for chapter in source_by_id[id]["coverage"]}
    assert set(person["chapters"]) <= evidence, (person["id"], set(person["chapters"]) - evidence)
    if person["debate"]:
        assert any(d["id"] == person["debate"] and d["chapter"] in person["chapters"] for d in debates)
people_index = [{k: person[k] for k in ("id", "name", "area", "chapters")} for person in people]
payloads["people"] = write_payload("people", people)
search_pointer = root / "site/pagefind-current.txt"
search_version = search_pointer.read_text(encoding="ascii").strip() if search_pointer.is_file() else ""
search_entry = f"pagefind/{search_version}/pagefind.js"
if not re.fullmatch(r"[0-9a-f]{12}", search_version) or not (root / "site" / search_entry).is_file():
    search_entry = ""
def review_hash(card):
    key = json.dumps([card["chapter"], card["question"]], ensure_ascii=False, separators=(",", ":"))
    value = 2166136261
    raw = key.encode("utf-16-le")
    for pos in range(0, len(raw), 2):
        value = (value ^ int.from_bytes(raw[pos:pos+2], "little")) * 16777619 & 0xFFFFFFFF
    return value

review_hashes = sorted({review_hash(c) for c in cards})
assert len(review_hashes) == len(cards), "Duplicate review key or hash collision"

def base36(value):
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    encoded = ""
    while value:
        value, digit = divmod(value, len(digits))
        encoded = digits[digit] + encoded
    return encoded or "0"

# Keep the public catalogue interface and card IDs unchanged. Sorted hashes fit
# in short base-36 deltas, avoiding a long decimal list on every reader page.
review_hash_deltas = ".".join(base36(value - previous)
                              for previous, value in zip([0, *review_hashes], review_hashes))
daily_ids = ("O-01", "O-02", "O-03", "O-04", "O-05", "H-01", "H-03", "F-15", "E-01", "S-01", "A-02")
daily_cards = [next(c for c in cards if c["chapter"] == id) for id in daily_ids]
area_guides = json.loads((vault / "_служебное/area-guides.json").read_text(encoding="utf-8"))
assert set(area_guides) == set(areas)
for code, guide in area_guides.items():
    steps = dict.fromkeys(r["step"] for r in records.values() if r["area"] == code)
    assert len(guide["checks"]) == len(steps), (code, len(steps))
    guide["checks"] = dict(zip(steps, guide["checks"]))
payloads["weeklyPractice"] = write_payload("weeklyPractice", [
    (vault / "06_Практика" / f"Неделя-{week:02d}.md").read_text(encoding="utf-8")
    for week in range(1, 12)
])
payloads["areaChecks"] = write_payload("areaChecks", [[code, guide["checks"]] for code, guide in area_guides.items()])

palette = json.loads((root / "area-palette.json").read_text(encoding="utf-8"))
assert set(palette) == set(areas) and all(re.fullmatch(r"#[0-9A-Fa-f]{6}", color) for color in palette.values())
reader_records = [
    dict({key: value for key, value in record.items() if key not in {"visual", "sources"}},
         sourceCount=len(record.get("sources", ())))
    for record in records.values()
]
data = {"areaPalette": palette, "areaGuides": {code: {"why": guide["why"]} for code, guide in area_guides.items()}, "reviewCounts": Counter(c["chapter"] for c in cards), "reviewHashes": review_hash_deltas, "dailyCards": daily_cards, "fullText": search_entry, "people": people_index, "debates": debate_index, "payloads": payloads, "charts": {id: chart for id, chart in charts.items() if chart.get("scope") != "lesson"}, "terms": term_index, "timeline": timeline, "assessment": assessment, "areas": areas, "chapters": lesson_index, "records": reader_records, "weeks": weeks}
(root/"site/catalogue.js").write_text("window.CATALOGUE = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
public_base = "https://niksoul1881.github.io/gumanitar/"
site_dir = root / "site"
read_dir = site_dir / "read"
read_dir.mkdir(exist_ok=True)
def home_constellation():
    points = {}
    for i, code in enumerate(areas):
        angle = 2 * pi * i / len(areas) - pi / 2
        points[code] = (205 + 146 * cos(angle), 205 + 146 * sin(angle))
    weights = Counter(
        tuple(sorted((r["area"], records[dep]["area"])))
        for r in records.values() for dep in r["needs"]
        if dep in records and r["area"] != records[dep]["area"])
    chunks = ['<svg viewBox="0 0 410 410" class="hero-constellation" role="group" aria-label="Карта областей">']
    for radius in (62, 108, 146, 178):
        chunks.append(f'<circle cx="205" cy="205" r="{radius}" class="constellation-orbit"/>')
    for (a, b), weight in sorted(weights.items(), key=lambda item: (item[1], item[0])):
        x1, y1 = points[a]
        x2, y2 = points[b]
        chunks.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" class="constellation-line" stroke-width="{min(3, .45 + weight * .24):.2f}"/>')
    for code, (x, y) in points.items():
        title = escape(areas[code], quote=True)
        chunks.append(f'<a href="area/{code}.html" class="constellation-link" aria-label="{title}"><title>{title}</title><circle cx="{x:.2f}" cy="{y:.2f}" r="22" class="constellation-target"/>')
        chunks.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="12" fill="{palette[code]}" class="constellation-node"/>')
        chunks.append(f'<text x="{x:.2f}" y="{y + 3.5:.2f}" text-anchor="middle">{code}</text></a>')
    return "".join(chunks) + '</svg>'

def home_area_tiles():
    totals = Counter(record["area"] for record in records.values())
    ready = Counter(records[chapter]["area"] for chapter in chapters)
    return "".join(
        f'<a href="area/{code}.html" class="area-tile" data-area="{code}" style="--subject:{palette[code]}">'
        f'<span>{code}</span><strong>{escape(title)}</strong><small>{ready[code]} / {totals[code]} глав</small></a>'
        for code, title in areas.items())


def og_cover(id, title, area):
    key = "\n".join(("paper-og-v1", id, title, area))
    version = hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]
    name = f"og/{id}.{version}.jpg"
    if not (site_dir / name).is_file():
        return ""
    return (f'<meta property="og:image" content="{public_base}{name}">'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta property="og:image:alt" content="{escape(title, quote=True)}">'
            '<meta name="twitter:card" content="summary_large_image">')

home_cover = og_cover("atlas", "Пойми, как устроен мир", "Энциклопедия гуманитарных наук")
cover_marker = r"<!-- home-cover:start -->.*?<!-- home-cover:end -->"
if home_cover:
    home_tags = ('<meta property="og:type" content="website">'
                 f'<meta property="og:url" content="{public_base}">'
                 '<meta property="og:title" content="Элитный гуманитарий">'
                 '<meta property="og:description" content="Энциклопедия, учебные маршруты и тренажёр.">'
                 + home_cover)
    home_path = site_dir / "index.html"
    raw_home = home_path.read_text(encoding="utf-8")
    new_home = re.sub(cover_marker, lambda _: "<!-- home-cover:start -->"+home_tags+"<!-- home-cover:end -->", raw_home, count=1)
    if new_home != raw_home:
        home_path.write_text(new_home, encoding="utf-8")

entry_path = root / "reader-entry.js"
entry_source = entry_path.read_text(encoding="utf-8").strip()
entry_pattern = r'<script data-reader-boot data-scripts="[^"]+">.*?</script>'
legacy_entry = '<script defer src="catalogue.js"></script><script defer src="app.js"></script>'

def reader_entry(prefix=""):
    scripts = f"{prefix}catalogue.js {prefix}app.js"
    return f'<script data-reader-boot data-scripts="{scripts}">{entry_source}</script>'

hero_marker = r"<!-- constellation:start -->.*?<!-- constellation:end -->"
home_path = site_dir / "index.html"
raw_home = home_path.read_text(encoding="utf-8")
if re.search(entry_pattern, raw_home, re.S):
    home_with_entry = re.sub(entry_pattern, lambda _: reader_entry(), raw_home, count=1, flags=re.S)
elif legacy_entry in raw_home:
    home_with_entry = raw_home.replace(legacy_entry, reader_entry(), 1)
else:
    raise ValueError("Missing home reader entry")
new_home = re.sub(hero_marker, lambda _: "<!-- constellation:start -->" + home_constellation() + "<!-- constellation:end -->", home_with_entry, count=1)
area_map_pattern = r'(<div id="area-map" aria-label="Области знаний">).*?(</div>)'
new_home = re.sub(area_map_pattern, lambda m: m[1]+home_area_tiles()+m[2], new_home, count=1)
new_home = re.sub(r'(<p id="hero-stats" class="hero-stats">).*?(</p>)',
                  lambda m: m[1]+f"{len(records)} тем · {len(areas)} областей · глав доступно: {len(chapters)}"+m[2], new_home, count=1)
new_home = re.sub(r'(<p id="continue-context" class="continue-context">).*?(</p>)',
                  lambda m: m[1]+escape(records["O-01"]["title"])+m[2], new_home, count=1)
if new_home != raw_home:
    home_path.write_text(new_home, encoding="utf-8")
page_template = re.sub(entry_pattern, lambda _: reader_entry("../"), new_home, count=1, flags=re.S)
page_template = re.sub(cover_marker, "", page_template, count=1)
page_template = re.sub(hero_marker, "", page_template, count=1)
page_template = re.sub(area_map_pattern, r"\1\2", page_template, count=1)
page_template = page_template.replace('<a id="open-map" href="#area-map-title">Открыть карту областей ↓</a>',
                                      '<button id="open-map">Открыть карту областей ↓</button>', 1)
page_template = re.sub(r'\b(src|href)="((?:fonts|icons|assets)/[^"]+|(?:manifest\.webmanifest|style\.css|catalogue\.js|app\.js|review\.tsv))"', r'\1="../\2"', page_template)

def json_ld(value):
    safe = json.dumps(value, ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/ld+json">{safe}</script>'

def breadcrumb(entries):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": label, "item": url}
            for i, (label, url) in enumerate(entries, 1)
        ],
    }

home_crumb = ("Элитный гуманитарий", public_base)
urls = [public_base, public_base + PLAN_PATH]
(site_dir / PLAN_PATH).write_text(reading_plan_html(vault, books, public_base), encoding="utf-8")
area_dir = site_dir / "area"
area_dir.mkdir(exist_ok=True)
def initial_prerequisite(record, seen):
    if record["id"] in seen:
        return None
    seen.add(record["id"])
    for dep in record["needs"]:
        if dep not in records or dep in seen:
            continue
        earlier = initial_prerequisite(records[dep], seen)
        if earlier or dep in chapters:
            return earlier or dep
    return None


def area_topic_link(chapter_id, label=None):
    record = records[chapter_id]
    ready = chapter_id in chapters
    label = label or f"{chapter_id} · {record['title']}" + ("" if ready else " · в плане")
    if ready:
        return f'<a class="topic-link" href="../read/{chapter_id}.html">{escape(label)}</a>'
    return f'<a class="topic-link planned" href="../#{chapter_id}">{escape(label)}</a>'


def area_prerequisites(prefix, record):
    return '<p>' + escape(prefix) + ", ".join(area_topic_link(dep) for dep in record["needs"]) + '</p>'


def area_ladder(rows, checks):
    groups = {}
    for record in rows:
        groups.setdefault(record["step"], []).append(record)
    labels = {"draft": "Черновик", "checked": "Проверен", "compared": "Сверен с текстом"}
    sections = []
    for index, (step, members) in enumerate(groups.items(), 1):
        items = []
        for record in members:
            chapter_id = record["id"]
            state = "Не начато" if chapter_id in chapters else "В плане"
            if record.get("editorial"):
                state += " · " + labels[record["editorial"]]
            if record.get("extra"):
                state += " · Личная глава"
            link = area_topic_link(chapter_id, f"{chapter_id} · {record['title']}")
            needs = area_prerequisites("Сначала: ", record) if record["needs"] else ""
            items.append(f'<li>{link}<div class="area-topic-meta"><small>{escape(state)}</small>{needs}</div></li>')
        check = checks.get(step)
        criterion = f'<p class="area-check">Этап освоен, если {escape(check)}.</p>' if check else ""
        sections.append(
            f'<section class="area-step"><span class="step-index" aria-hidden="true">{index:02d}</span>'
            f'<h2>{escape(step or "Темы")}</h2><p>0 / {len(members)} прочитано</p>{criterion}'
            + '<ol>' + "".join(items) + '</ol></section>'
        )
    return "".join(sections)


for code, title in areas.items():
    link = f"{public_base}area/{code}.html"
    urls.append(link)
    guide = area_guides[code]["why"]
    rows = [r for r in records.values() if r["area"] == code]
    ready = [r for r in rows if r["id"] in chapters]
    first = (ready or rows)[0]
    required = initial_prerequisite(first, set()) if ready else None
    start = f"../read/{required or first['id']}.html" if ready else f"../#{first['id']}"
    html = page_template.replace("<title>Элитный гуманитарий</title>", f"<title>{escape(title)} — Элитный гуманитарий</title>", 1)
    html = re.sub(r'<meta name="description" content="[^"]*">', lambda _: f'<meta name="description" content="{escape(guide, quote=True)}">', html, count=1)
    html = html.replace(f'<link rel="canonical" href="{public_base}">', f'<link rel="canonical" href="{link}">', 1)
    html = html.replace('<section class="hero" id="home-hero">', '<section class="hero" id="home-hero" hidden>', 1)
    html = html.replace('<section id="catalogue">', '<section id="catalogue" hidden>', 1)
    html = html.replace('<section id="area-detail" hidden', f'<section id="area-detail" data-static-area style="--subject:{palette[code]}"', 1)
    html = html.replace('id="area-back" href="#"', 'id="area-back" href="../"', 1)
    html = html.replace('id="area-code"></p>', f'id="area-code">ОБЛАСТЬ · {code}</p>', 1)
    html = html.replace('id="area-title" tabindex="-1"></h1>', f'id="area-title" tabindex="-1">{escape(title)}</h1>', 1)
    html = html.replace('id="area-why"></p>', f'id="area-why">{escape(guide)}</p>', 1)
    html = html.replace('id="area-progress-label"></p>', f'id="area-progress-label">Прочитано 0 из {len(rows)} тем · доступно {len(ready)} глав</p>', 1)
    html = html.replace('id="area-progress" aria-labelledby=', f'id="area-progress" max="{len(rows)}" value="0" aria-labelledby=', 1)
    start_label = (f"Сначала база · {required}" if required else
                   f"Открыть первую главу · {first['id']}" if ready else f"Открыть первую тему · {first['id']}")
    html = html.replace('id="area-start" class="primary" href="#">К первой главе</a>',
                        f'id="area-start" class="primary" href="{start}">{start_label}</a>', 1)
    if required:
        html = html.replace('id="area-start-skip" href="#" hidden></a>', f'id="area-start-skip" href="../read/{first["id"]}.html">Сразу к главе · {first["id"]}</a>', 1)
    first_link = area_topic_link(first["id"], f"{first['id']} · {first['title']}")
    explanation = (area_prerequisites("У этой темы есть ещё не прочитанные пререквизиты: ", first) if first["needs"] else
                   "<p>По текущим отметкам дополнительные темы перед ней не нужны.</p>" if ready else
                   "<p>В этой области пока нет опубликованных глав.</p>")
    html = html.replace('id="area-start-info" class="area-start-info"></div>',
                        f'id="area-start-info" class="area-start-info"><strong>С чего начать</strong>{first_link}{explanation}</div>', 1)
    html = html.replace('id="area-permalink" href="#" hidden', f'id="area-permalink" href="{code}.html"', 1)
    html = html.replace('id="area-view-graph" href="#graph"', f'id="area-view-graph" href="../#graph-area-{code}"', 1)
    ladder = area_ladder(rows, area_guides[code]["checks"])
    html = html.replace('id="area-steps"></div>', f'id="area-steps">{ladder}</div>', 1)
    collection = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": link,
                  "name": title, "description": guide, "inLanguage": "ru", "isPartOf": public_base}
    html = html.replace("</head>", json_ld(collection) + json_ld(breadcrumb([home_crumb, (title, link)])) + "</head>", 1)
    (area_dir / f"{code}.html").write_text(html, encoding="utf-8")

def preview_inline(text):
    """Render only the safe inline markup understood by the lesson preview."""
    def part(value):
        if value.startswith("**") and value.endswith("**"):
            return "<strong>" + escape(value[2:-2]) + "</strong>"
        if value.startswith("\x60") and value.endswith("\x60"):
            return "<code>" + escape(value[1:-1]) + "</code>"
        return escape(value)
    text = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m[1].split("|")[-1], text)
    text = re.sub(r"\[([^\]]+)\]\(https://[^)]+\)", r"\1", text)
    return "".join(part(value) for value in re.split(r"(\*\*[^*\n]+\*\*|\x60[^\x60\n]+\x60)", text) if value)


def preview_summary(text):
    match = re.search(r"(?m)^> \[!summary\] ([^\n]+)\n((?:>[^\n]*(?:\n|$))+)", text)
    if not match:
        return ""
    paragraphs = [line[1:].strip() for line in match[2].splitlines() if line[1:].strip()]
    if not paragraphs:
        return ""
    body = "".join("<p>" + preview_inline(line) + "</p>" for line in paragraphs)
    return '<div class="callout callout-summary" data-static-summary><strong>' + preview_inline(match[1]) + "</strong>" + body + "</div>"

for id, text in sorted(chapters.items()):
    title = records[id]["title"]
    opening = next((line for line in text.splitlines() if line.strip() and not line.startswith(("#",">","!","|","-","["))), "")
    opening = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", opening)
    opening = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m[1].split("|")[-1], opening)
    excerpt = opening[:420].strip()
    if len(opening) > 420:
        excerpt = excerpt.rsplit(" ", 1)[0] + "…"
    # Keep the actual first paragraph in the initial reader HTML when reasonably sized.
    # The SEO excerpt remains short and independent of the visible opening.
    static_opening = opening.strip() if len(opening) <= 1200 else excerpt
    description = excerpt[:155].rsplit(" ", 1)[0] + "…" if len(excerpt) > 155 else excerpt
    description = lesson_descriptions[id] or description or f'{title}. Глава энциклопедии.'
    link = f"{public_base}read/{id}.html"
    urls.append(link)
    code = records[id]["area"]
    area_link = f"{public_base}area/{code}.html"
    meta = {"@context": "https://schema.org", "@type": ["Article", "LearningResource"], "url": link,
            "name": title, "headline": title, "description": description, "inLanguage": "ru",
            "isPartOf": {"@id": area_link}}
    metadata = json_ld(meta) + json_ld(breadcrumb([home_crumb, (areas[code], area_link), (title, link)]))
    html = page_template.replace("<title>Элитный гуманитарий</title>", f"<title>{escape(title)} — Элитный гуманитарий</title>", 1)
    html = re.sub(r'<meta name="description" content="[^"]*">', lambda _: f'<meta name="description" content="{escape(description, quote=True)}">', html, count=1)
    html = html.replace(f'<link rel="canonical" href="{public_base}">', f'<link rel="canonical" href="{link}">', 1)
    html = html.replace("</head>", f'<meta property="og:type" content="article"><meta property="og:url" content="{link}"><meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(description, quote=True)}">{og_cover(id, title, areas[records[id]["area"]])}{metadata}</head>', 1)
    html = html.replace('<section class="hero" id="home-hero">', '<section class="hero" id="home-hero" hidden>', 1)
    html = html.replace('<section id="catalogue">', '<section id="catalogue" hidden>', 1)
    html = html.replace('id="reader-home-breadcrumb" href="./"', 'id="reader-home-breadcrumb" href="../"', 1)
    html = html.replace('id="reader-area-breadcrumb" href="#" hidden></a>',
                        f'id="reader-area-breadcrumb" href="../area/{code}.html">{escape(areas[code])}</a>', 1)
    html = html.replace('id="chapter-title" tabindex="-1"></h1>',f'id="chapter-title" tabindex="-1">{escape(title)}</h1>',1)
    record = records[id]
    state = record["editorial"]
    badge = {"draft": "Черновик", "checked": "Проверен", "compared": "Сверен с текстом"}[state]
    status = " \u00b7 ".join(str(part) for part in (id, areas[record["area"]], record.get("step")) if part)
    if record.get("extra"):
        status += " · Личная глава"
    html = html.replace('<section id="chapter" hidden>', '<section id="chapter" data-static-reader>', 1)
    html = re.sub(r'(<progress id="reader-progress"[^>]+) hidden>', r'\1>', html, count=1)
    html = html.replace('id="status"></p>', f'id="status">{escape(status)}</p>', 1)
    html = html.replace('id="editorial-badge" class="editorial-badge"></span>', f'id="editorial-badge" class="editorial-badge" data-status="{state}">{badge}</span>', 1)
    html = html.replace('id="lesson-reading-time" class="lesson-reading-time" hidden></span>', f'id="lesson-reading-time" class="lesson-reading-time">около {record["minutes"]} мин без практики</span>', 1)
    html = html.replace('id="reader-tools" class="reader-tools" hidden>', 'id="reader-tools" class="reader-tools">', 1)
    html = html.replace('id="lesson-permalink" href="#"', f'id="lesson-permalink" href="{link}"', 1)
    html = html.replace('id="lesson-evidence" class="lesson-evidence" hidden>', 'id="lesson-evidence" class="lesson-evidence">', 1)
    html = html.replace('id="lesson-evidence-summary">Проверка и источники</summary>', f'id="lesson-evidence-summary">Проверка и источники · {len(record["sources"])}</summary>', 1)
    html = html.replace('id="back">← К каталогу</button>', 'id="back">← Назад</button>', 1)
    if len(re.findall(r"^## ", text, re.M)) >= 2:
        html = html.replace('aria-controls="reader-outline-sheet" aria-expanded="false" hidden>', 'aria-controls="reader-outline-sheet" aria-expanded="false" disabled>', 1)
    html = html.replace('<div id="reading">', f'<div id="reading"><p>{preview_inline(static_opening)}</p>{preview_summary(text)}<noscript><p>Для чтения полной главы включи JavaScript.</p></noscript>', 1)
    entry_script = '<script data-reader-boot'
    preload = f'<link rel="preload" href="../{lesson_index[id]}" as="script" fetchpriority="low">'
    if entry_script not in html:
        raise ValueError(f"Missing reader entry script: {id}")
    html = html.replace(entry_script, preload + entry_script, 1)
    (read_dir / f"{id}.html").write_text(html, encoding="utf-8")
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sitemap += ''.join(f'  <url><loc>{escape(link)}</loc></url>\n' for link in urls) + '</urlset>\n'
(site_dir / "sitemap.xml").write_text(sitemap, encoding="utf-8")
print(f"{len(records)} topics, {len(areas)} areas, {len(weeks)} weeks, {len(chapters)} drafts")
for issue in issues:
    print("Unresolved prerequisite:", issue)

review_export = site_dir / "review.tsv"
with review_export.open("w", encoding="utf-8", newline="") as stream:
    stream.write("#separator:Tab\n#html:false\n#columns:Front\tBack\tTags\n#tags column:3\n")
    writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
    exported_fronts = set()
    for card in sorted(cards, key=lambda x: (x["chapter"], x["question"])):
        chapter = card["chapter"]
        front = f"[{chapter}] {card['question']}"
        if front in exported_fronts:
            raise ValueError(f"{chapter}: repeated Anki question {card['question']}")
        exported_fronts.add(front)
        writer.writerow((front, card["answer"], f"Элитный-гуманитарий::{chapter}"))

vault_review = vault / "07_Повторение/Карточки Anki.tsv"
vault_review.parent.mkdir(parents=True, exist_ok=True)
vault_review.write_bytes(review_export.read_bytes())

# Fingerprint the offline core so updated chapters install as one new edition.
offline = hashlib.sha256()
for name in ("index.html", "app.js", "style.css", "catalogue.js", "review.tsv", PLAN_PATH,
             "manifest.webmanifest", "icons/atlas.svg", "assets/atlas-land.svg", "assets/atlas-europe-1914.svg", "assets/atlas-europe-1924.svg", "assets/atlas-europe-1950.svg", "assets/atlas-europe-1993.svg", "fonts/inter-ru-en.woff2", "fonts/literata-ru-en.woff2", "sw.js"):
    offline.update((root / "site" / name).read_bytes().replace(b"\r\n", b"\n"))
for area_page in sorted(area_dir.glob("*.html")):
    offline.update(area_page.read_bytes().replace(b"\r\n", b"\n"))
(root / "site/offline-version.js").write_text(
    f'self.EG_OFFLINE_REV = "{offline.hexdigest()[:16]}";\n', encoding="utf-8")

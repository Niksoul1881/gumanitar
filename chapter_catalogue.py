"""Load the approved study plan and personal additions from their Markdown folders."""
import json
from pathlib import Path
import re

TOPIC_ID = r"[A-Z]-[0-9]{2,6}"
STAGE = re.compile(r"^Ступень (\d+)\b")


def _fields(path):
    text = path.read_text(encoding="utf-8-sig")
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    if not match:
        raise ValueError(f"{path.name}: expected Markdown front matter")
    fields, list_field = {}, None
    for line in match[1].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if entry := re.fullmatch(r"[ \t]*-[ \t]+(.+)", line):
            if list_field is None:
                raise ValueError(f"{path.name}: list item has no property")
            fields[list_field].append(entry[1].strip())
            continue
        field = re.fullmatch(r"([\w]+):[ \t]*(.*?)\s*", line)
        if not field or field[1] in fields:
            raise ValueError(f"{path.name}: expected unique front matter fields")
        key, value = field.groups()
        list_field = key if not value else None
        fields[key] = value if value else []
    return fields, text[match.end():]


def _scalar(value):
    if not isinstance(value, str):
        raise ValueError('expected a scalar')
    if value.startswith('"'):
        return json.loads(value)
    if value.startswith("'"):
        if len(value) < 2 or not value.endswith("'"):
            raise ValueError("unclosed string")
        return value[1:-1].replace("''", "'")
    return re.split(r"\s+#", value, maxsplit=1)[0].strip()


def chapter_description(frontmatter, id):
    """Read the authored one-line SEO description, if provided."""
    match = re.search(r"(?m)^description:[ \t]*(.*)$", frontmatter)
    if not match or not match[1].strip():
        return ""
    try:
        value = _scalar(match[1].strip())
        if not value.strip() or "\n" in value or "\r" in value or value in {">", ">-", "|", "|-"}:
            raise ValueError("expected one line")
        return value.strip()
    except (ValueError, TypeError) as err:
        raise ValueError(f"{id}: description should be one line of text") from err


def _list(value):
    if isinstance(value, list):
        values = [_scalar(part) for part in value]
    else:
        if not re.fullmatch(r"\[[^\[\]]*\]", value):
            raise ValueError("expected an inline or block list")
        inner = value[1:-1].strip()
        values = [_scalar(part.strip()) for part in inner.split(",")] if inner else []
    if any(not isinstance(value, str) or not value.strip() for value in values):
        raise ValueError("empty list item")
    return values


def _addition(path, code, label, stage_labels):
    meta, text = _fields(path)
    required = ("id", "title", "область", "ступень", "длительность", "нужно_до",
                "открывает", "следующий_урок", "статус_источников", "проверен", "теги")
    for field in required:
        if field not in meta:
            raise ValueError(f"{path.name}: missing {field}")
    try:
        id = _scalar(meta["id"])
        title = _scalar(meta["title"])
        area = _scalar(meta["область"])
        stage = _scalar(meta["ступень"])
        duration = _scalar(meta["длительность"])
        needs = _list(meta["нужно_до"])
        opens = _list(meta["открывает"])
        next_id = _scalar(meta["следующий_урок"])
        sources = _scalar(meta["статус_источников"])
        tags = _list(meta["теги"])
    except (ValueError, TypeError) as err:
        raise ValueError(f"{path.name}: malformed front matter") from err
    if not re.fullmatch(TOPIC_ID, path.stem) or id != path.stem or not id.startswith(code + "-"):
        raise ValueError(f"{path.name}: id must match its filename and area")
    if area not in (code, label, path.parent.parent.name):
        raise ValueError(f"{path.name}: invalid область for this folder")
    if not isinstance(title, str) or not title.strip() or "\n" in title:
        raise ValueError(f"{path.name}: expected a one-line title")
    if stage not in stage_labels:
        raise ValueError(f"{path.name}: ступень must be an existing stage of {code}")
    if not isinstance(duration, str) or not re.fullmatch(r"[1-9]\d*", duration):
        raise ValueError(f"{path.name}: длительность must be a positive number of minutes")
    if meta["проверен"] not in {"true", "false"}:
        raise ValueError(f"{path.name}: проверен must be true or false")
    if not isinstance(sources, str) or not sources.strip() or not tags:
        raise ValueError(f"{path.name}: expected статус_источников and at least one тег")
    if not re.search(r"(?m)^# \S", text) or not re.search(r"(?m)^> \[!summary\] ", text):
        raise ValueError(f"{path.name}: expected a heading and a Коротко callout")
    refs = needs + opens + ([] if next_id == "null" else [next_id])
    if len(set(needs)) != len(needs) or len(set(opens)) != len(opens) or any(
        not isinstance(ref, str) or not re.fullmatch(TOPIC_ID, ref) or ref == id
        for ref in refs
    ):
        raise ValueError(f"{path.name}: invalid dependency ID")
    wikilinks = set(re.findall(r"\[\[(" + TOPIC_ID + r")(?:\|[^\]]+)?\]\]", text))
    return {"id": id, "title": title.strip(), "area": code, "step": stage_labels[stage],
            "needs": needs, "visual": "", "extra": True}, set(refs) | wikilinks


def add_chapters(records, areas, paths):
    folders, stages, extra_refs = {}, {}, {}
    for path in paths.values():
        planned = records.get(path.stem)
        if planned:
            code = planned["area"]
            if folders.setdefault(path.parent, code) != code:
                raise ValueError(f"Mixed areas in {path.parent.name}")
    for record in records.values():
        label = record["step"]
        if match := STAGE.match(label):
            stages.setdefault(record["area"], {})[match[1]] = label
    for id, path in sorted(paths.items()):
        if id in records:
            continue
        if not (code := folders.get(path.parent)):
            raise ValueError(f"{path.name}: use an existing area’s главы folder")
        record, refs = _addition(path, code, areas[code], stages[code])
        records[id], extra_refs[id] = record, refs
    for id, refs in extra_refs.items():
        missing = sorted(refs - records.keys())
        if missing:
            raise ValueError(f"{id}: unknown chapter link: {', '.join(missing)}")
    complete, open_chain = set(), set()
    def visit(id):
        if id in open_chain:
            raise ValueError(f"{id}: circular prerequisite among added chapters")
        if id in complete or id not in extra_refs:
            return
        open_chain.add(id)
        for ref in records[id]["needs"]:
            visit(ref)
        open_chain.remove(id)
        complete.add(id)
    for id in extra_refs:
        visit(id)


def load_catalogue(vault: Path):
    plan = (vault / "_служебное/01-OGLAVLENIE-v1.md").read_text(encoding="utf-8-sig")
    records, areas, weeks = {}, {}, []
    area, step = None, ""
    for line in plan.splitlines():
        if match := re.match(r"^## \[([A-Z])\] (.+)$", line):
            area, label = match.groups()
            areas[area] = label
        if line.startswith("### "):
            step = line[4:]
        row = [x.strip() for x in line.strip("|").split("|")]
        if not line.startswith("|") or len(row) != 4:
            continue
        if row[0].isdigit() and 1 <= int(row[0]) <= 12 and area is None:
            weeks.append({"week": int(row[0]), "main": row[1], "parallel": row[2], "practice": row[3]})
        if re.fullmatch(TOPIC_ID, row[0]):
            id, title, depends, visual = row
            if id in records or id[0] != area:
                raise ValueError(f"Invalid catalogue row: {id}")
            records[id] = {"id": id, "title": title, "area": area, "step": step,
                           "needs": re.findall(TOPIC_ID, depends), "visual": visual}
    if (len(weeks), len(areas), len(records)) != (12, 14, 324):
        raise ValueError("Approved study plan must keep 12 weeks, 14 areas and 324 topics")
    paths = {}
    for path in (vault / "01_Области").rglob("*.md"):
        if path.parent.name != "главы":
            continue
        if path.stem in paths:
            raise ValueError(f"Duplicate chapter filename: {path.name}")
        paths[path.stem] = path
    add_chapters(records, areas, paths)
    return records, areas, weeks, paths

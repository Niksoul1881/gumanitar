#!/usr/bin/env python3
"""
Сборка промптов по урокам из оглавления.

Использование:
    python build_prompts.py                  # все уроки -> prompts/ID.md + tracker.csv
    python build_prompts.py --only H-36 F-15 # только выбранные
    python build_prompts.py --area H         # вся область

Для каждого урока: мастер-промпт + модуль области + паспорт.
Поля ЗАПОЛНИТЬ в паспорте заполняются вручную (книги, статус источников).
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOC = ROOT / "01-OGLAVLENIE-v1.md"
MASTER = ROOT / "02-MASTER-PROMPT.md"
MODULES = ROOT / "03-MODULI-OBLASTEJ.md"
OUT = ROOT / "prompts"

AREA_RE = re.compile(r"^## \[([A-Z]{1,2})\]\s*(.+?)\s*(?:\(.*\))?\s*$")
STEP_RE = re.compile(r"^### (.+?)\s*$")
ROW_RE = re.compile(
    r"^\|\s*([A-Z]{1,2}-\d{2})\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$"
)


def parse_toc(path):
    lessons = []  # в порядке файла
    area_code = area_name = step = None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = AREA_RE.match(line)
        if m:
            area_code, area_name, step = m.group(1), m.group(2), None
            continue
        m = STEP_RE.match(line)
        if m:
            step = m.group(1)
            continue
        m = ROW_RE.match(line)
        if m and area_code:
            lid, question, prereq, visual = m.groups()
            prereqs = [] if prereq.strip() in ("—", "-") else [
                p.strip() for p in prereq.split(",") if p.strip()
            ]
            lessons.append(
                {
                    "id": lid,
                    "question": question,
                    "prereqs": prereqs,
                    "visual": visual,
                    "area_code": area_code,
                    "area": area_name,
                    "step": step or "",
                }
            )
    return lessons


def parse_modules(path):
    modules, code, buf = {}, None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = AREA_RE.match(line)
        if m:
            if code:
                modules[code] = "\n".join(buf).strip()
            code, buf = m.group(1), [line]
        elif code:
            buf.append(line)
    if code:
        modules[code] = "\n".join(buf).strip()
    return modules


def build_passport(lesson, by_id, area_order, dependents):
    area_ids = area_order[lesson["area_code"]]
    idx = area_ids.index(lesson["id"])
    prev_id = area_ids[idx - 1] if idx > 0 else None
    next_id = area_ids[idx + 1] if idx + 1 < len(area_ids) else None

    def title(i):
        t = by_id.get(i)
        return f"{i} — {t['question']}" if t else f"{i} — (нет в оглавлении)"

    lines = [
        "```yaml",
        f"id: {lesson['id']}",
        f"область: {lesson['area']} [{lesson['area_code']}]",
        f"ступень: {lesson['step']}",
        f"вопрос: {lesson['question']}",
        "нужно_знать_до:",
    ]
    lines += [f"  - {title(p)}" for p in lesson["prereqs"]] or ["  - (ничего, урок открывается сразу)"]
    lines.append("после_этого_открываются:")
    deps = dependents.get(lesson["id"], [])
    lines += [f"  - {title(d)}" for d in deps] or ["  - (пока нет)"]
    lines += [
        f"предыдущий_в_области: {title(prev_id) if prev_id else '—'}",
        f"следующий_в_области: {title(next_id) if next_id else '—'}",
        f"визуал_ядро: {lesson['visual']}",
        "статус_источников: ЗАПОЛНИТЬ  # описание / фрагмент / полный текст",
        "книги_из_библиотеки: ЗАПОЛНИТЬ  # какие книги и главы относятся к теме",
        "что_должен_уметь_читатель_после: ЗАПОЛНИТЬ  # 1–3 действия: объяснить, сравнить, проверить, защитить",
        "версии_для_блока_спор: ЗАПОЛНИТЬ  # 2–3 конкурирующих объяснения, если уже известны",
        "```",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="ID уроков, например H-36 F-15")
    ap.add_argument("--area", help="код области, например H")
    ap.add_argument("--out", type=Path, default=OUT, help="каталог для сборки промптов и трекера")
    args = ap.parse_args()
    out = args.out.resolve()

    lessons = parse_toc(TOC)
    if not lessons:
        sys.exit("Не удалось прочитать оглавление.")
    modules = parse_modules(MODULES)
    master = MASTER.read_text(encoding="utf-8").strip()

    by_id = {l["id"]: l for l in lessons}
    area_order = {}
    for l in lessons:
        area_order.setdefault(l["area_code"], []).append(l["id"])
    # Порядок в маршруте задаётся оглавлением, не числом в ID.
    dependents = {}
    for l in lessons:
        for p in l["prereqs"]:
            dependents.setdefault(p, []).append(l["id"])

    # проверка целостности
    problems = []
    for l in lessons:
        for p in l["prereqs"]:
            if p not in by_id:
                problems.append(f"{l['id']}: пререквизит {p} не найден")
        if l["area_code"] not in modules:
            problems.append(f"{l['id']}: нет модуля области {l['area_code']}")
    ids = [l["id"] for l in lessons]
    dupes = {i for i in ids if ids.count(i) > 1}
    for d in dupes:
        problems.append(f"{d}: повторяющийся ID")

    selected = lessons
    if args.only:
        wanted = set(args.only)
        selected = [l for l in lessons if l["id"] in wanted]
    elif args.area:
        selected = [l for l in lessons if l["area_code"] == args.area]

    if not selected:
        sys.exit("Нет тем по выбранному фильтру.")
    if problems:
        sys.exit("\n".join(problems))
    out.mkdir(parents=True, exist_ok=True)
    for l in selected:
        passport = build_passport(l, by_id, area_order, dependents)
        text = (
            f"{master}\n\n---\n\n# МОДУЛЬ ОБЛАСТИ\n\n{modules.get(l['area_code'], '')}\n\n"
            f"---\n\n# ПАСПОРТ УРОКА\n\n{passport}\n\n"
            "Начни с **Ответа 1: плана** (см. «Порядок работы»).\n"
        )
        (out / f"{l['id']}.md").write_text(text, encoding="utf-8")

    tracker = out / "tracker.csv"
    if not tracker.exists():
        with tracker.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["ID", "Область", "Ступень", "Вопрос", "Нужно до", "Статус", "Книги", "Заметки"])
            for l in lessons:
                w.writerow(
                    [l["id"], l["area"], l["step"], l["question"], ", ".join(l["prereqs"]), "не начат", "", ""]
                )

    print(f"Уроков в оглавлении: {len(lessons)}; собрано промптов: {len(selected)} -> {out}")
    if problems:
        print("\nПроблемы оглавления:")
        for p in problems:
            print(" -", p)
    else:
        print("Оглавление целостно: все пререквизиты найдены, модули на месте.")


if __name__ == "__main__":
    main()

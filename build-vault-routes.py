"""Generate linked Obsidian routes from the approved chapter catalogue."""
import argparse
from collections import defaultdict
import json
from os.path import relpath
from pathlib import Path
import re
from urllib.parse import quote, unquote

from book_catalogue import book_catalogue
from chapter_catalogue import TOPIC_ID, load_catalogue
from reading_plan import PLAN_SOURCE

VAULT = Path(__file__).resolve().parent / "vault"
START = Path("00_Старт/Старт.md")
WEEKLY = Path("00_Старт/Маршрут на 12 недель.md")
BOOKS = Path("05_Книги/Указатель книг.md")
PEOPLE = Path("03_Люди/Люди.md")
DEBATES = Path("04_Споры/Споры.md")
TIMELINE = Path("00_Старт/Хронология.md")


def link(label, target):
    label = label.replace("[", r"\[").replace("]", r"\]")
    return f"[{label}](<{quote(target.as_posix(), safe='/')}>)"


def reference_pages(vault, chapter_link, areas, records):
    def registry(name):
        return json.loads((vault / "_служебное" / f"{name}.json").read_text(encoding="utf-8"))

    sources = {item["id"]: item for item in registry("sources")}

    def source_link(id):
        record = sources[id]
        title = record["title"].replace("[", r"\[").replace("]", r"\]")
        return f"[{title}](<{record['url']}>)"

    back = link("К стартовой странице", START)
    debates = registry("debates")
    questions = {item["id"]: item["question"] for item in debates}
    people = ["# Люди", "", back, ""]
    for person in sorted(registry("people"), key=lambda item: item["name"]):
        people += [f"## {person['name']}", "", f"**{person['area']}**", "",
                   person["idea"], "", person["distinction"], "",
                   "Главы · " + ", ".join(map(chapter_link, person["chapters"])), ""]
        if person["debate"]:
            people += [link(questions[person["debate"]], DEBATES), ""]
        people += ["Источники · " + ", ".join(map(source_link, person["sources"])), ""]

    disputes = ["# Споры", "", back, "",
                "Сравни объяснения и предложи собственную проверку. Потом открой подсказку.", ""]
    for debate in debates:
        disputes += [f"## {debate['question']}", "", chapter_link(debate["chapter"]), ""]
        for version in debate["versions"]:
            disputes += [f"### {version['name']}", "", version["claim"], "",
                         f"**Что поддерживает.** {version['helps']}", "",
                         f"**Граница объяснения.** {version['limit']}", "",
                         "Источники · " + ", ".join(map(source_link, version["sources"])), ""]
        disputes += [debate["test"], "", "> [!hint]- Подсказка", f"> {debate['hint']}", ""]

    timeline = ["# Хронология", "", back, "",
                "Открой главу рядом с событием, чтобы прочитать контекст и разобрать источник.", ""]
    for event in sorted(registry("timeline"), key=lambda item: item["year"]):
        timeline.append(f"- **{event['date']}** · {event['event']}. "
                        f"{chapter_link(event['chapter'])} · {source_link(event['source'])}")
    books = ["# Указатель книг", "", back, "",
             "Здесь перечислены произведения и документы, которые разбираются в главах. "
             "Под каждым произведением указано, какой фрагмент материала использован.", "",
             link("Исходный список чтения", PLAN_SOURCE), ""]
    for book in book_catalogue(sources, areas, records):
        author = f"{book['author']}. " if book["author"] else ""
        books += [f"## {author}{book['title']}", ""]
        for id in book["sources"]:
            books += [f"**Источник.** {source_link(id)}", ""]
            for chapter, note in book["coverage"][id].items():
                books.append(f"- {chapter_link(chapter)} · {note}")
            books.append("")
    return {PEOPLE: people, DEBATES: disputes, TIMELINE: timeline, BOOKS: books}


def render(vault):
    records, areas, weeks, chapters = load_catalogue(vault)
    guides = json.loads((vault / "_служебное/area-guides.json").read_text(encoding="utf-8"))
    folders = {}
    routes = defaultdict(lambda: defaultdict(list))
    for id, record in records.items():
        area = record["area"]
        if id in chapters:
            folder = chapters[id].parent.parent.relative_to(vault)
            if folders.setdefault(area, folder) != folder:
                raise ValueError(f"Mixed folders for {area}")
        routes[area][record["step"]].append(record)
    if set(folders) != set(areas) or set(guides) != set(areas):
        raise ValueError("An area route or guide is missing")

    def chapter_link(id):
        if id not in chapters:
            return f"`{id}` · в плане"
        return link(id, chapters[id].relative_to(vault))

    def chapter_links(text):
        return re.sub(TOPIC_ID, lambda match: chapter_link(match[0]), text)

    area_routes = {code: folders[code] / f"Маршрут {code}.md" for code in areas}
    start = [
        "# Элитный гуманитарий", "",
        "Начни с " + link("O-01 «Как учиться, чтобы помнить»", chapters["O-01"].relative_to(vault)) +
        " и открой " + link("маршрут на 12 недель", WEEKLY) + ". "
        "Он связывает первые главы, чтение из соседних областей и задания на неделю.", "",
        "После чтения сформулируй главную мысль по памяти, реши задачу без подсказки и вернись к вопросу через несколько дней. "
        "Если понятие не удаётся применить, открой нужную ступень ещё раз или проверь свои знания на новом примере.", "",
        "## Области", "",
    ]
    for code, title in areas.items():
        start.append(f"- {link(title, area_routes[code])}. {guides[code]['why']}")
    start += [
        "", "## Справочники и практика", "",
        f"- {link('Хронология', TIMELINE)}",
        f"- {link('Люди', PEOPLE)}",
        f"- {link('Споры', DEBATES)}",
        f"- {link('Указатель книг', BOOKS)}",
        f"- {link('Словарь', Path('08_Словарь/Словарь.md'))}",
        f"- {link('Контрольная записка', Path('06_Практика/Неделя-12.md'))}",
        f"- {link('Полное утверждённое оглавление', Path('_служебное/01-OGLAVLENIE-v1.md'))}",
        f"- {link('Повторение и колода Anki', Path('07_Повторение/Повторение.md'))}",
        f"- {link('Шаблон прогресса', Path('00_Старт/Шаблон прогресса.md'))}",
    ]
    weekly = ["# Маршрут на 12 недель", "", link("К стартовой странице", START), "",
              "| Неделя | Основной трек | Параллельно | Практика |", "|---|---|---|---|"]
    for row in weeks:
        practice = Path("06_Практика") / f"Неделя-{row['week']:02d}.md"
        weekly.append(f"| {row['week']} | {chapter_links(row['main'])} | "
                      f"{chapter_links(row['parallel'])} | {link(row['practice'], practice)} |")
    weekly.extend(chapter_links(line) for line in (
        '',
        '## Как подготовиться к неделям 10 и 11',
        '',
        '**Неделя 10.** Читай в порядке P-01 → F-15 → P-02. Философская глава вводит понятия, которые понадобятся для разбора легитимности у Вебера.',
        '',
        '**Неделя 11.** Перед G-01 проверь, можешь ли объяснить связь между ростом военных расходов, налогами и устройством государства. Если эта тема новая, начни с исторических глав H-06 → H-07 → H-08 → H-09 → H-10 → H-12 → H-19. Разложи их на несколько недель в своём темпе и затем вернись к международным отношениям.',
    ))
    weekly += ["", f"На последней неделе выполни {link('контрольную записку', Path('06_Практика/Неделя-12.md'))}.",
               "Потом выбери следующую область на стартовой странице и начни с её первой ступени "
               "или с главы, для которой уже знаешь нужные понятия."]
    files = {START: start, WEEKLY: weekly, **reference_pages(vault, chapter_link, areas, records)}
    for code, title in areas.items():
        guide = guides[code]
        if len(guide["checks"]) != len(routes[code]):
            raise ValueError(f"{code}: the number of stage checks does not match the approved route")
        body = [f"# {title}", "", guide["why"], "", link("К стартовой странице", START), ""]
        for (stage, items), check in zip(routes[code].items(), guide["checks"], strict=True):
            body += [f"## {stage}", "", f"Самопроверка. {check[0].upper() + check[1:]}.", ""]
            for record in items:
                id = record["id"]
                title = f"{id} {record['title']}"
                if id in chapters:
                    entry = link(title, chapters[id].relative_to(vault))
                else:
                    entry = f"{title} · в плане"
                if record["needs"]:
                    entry += " · нужно до " + ", ".join(map(chapter_link, record["needs"]))
                body.append(f"- {entry}")
            body.append("")
        files[area_routes[code]] = body
    rendered = {path: "\n".join(lines).rstrip() + "\n" for path, lines in files.items()}
    # Relative Markdown destinations support Obsidian backlinks and local links on GitHub.
    references = re.compile(r"\]\(<((?!https?://)[^>]+)>\)")
    for path, page in rendered.items():
        def relative(match):
            target = Path(unquote(match[1]))
            if target not in rendered and not (vault / target).is_file():
                raise ValueError(f"{path}: missing target {target}")
            destination = Path(relpath(target, path.parent)).as_posix()
            return f"](<{quote(destination, safe='/')}>)"
        rendered[path] = references.sub(relative, page)
    return rendered


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check the generated routes without writing")
    options = parser.parse_args()
    pages = render(VAULT)
    stale = []
    for path, content in pages.items():
        target = VAULT / path
        if target.is_file() and target.read_text(encoding="utf-8") == content:
            continue
        if options.check:
            stale.append(path.as_posix())
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8", newline="\n")
    if stale:
        parser.exit(1, "Stale routes: " + ", ".join(stale) + "\n")
    print(f"{len(pages)} Obsidian route and reference pages; all local links resolve.")


if __name__ == "__main__":
    main()

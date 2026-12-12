"""Publish the reading list with links to passages used by the encyclopedia."""
from html import escape
from pathlib import Path
import re

PLAN_PATH = "reading-plan.html"
PLAN_SOURCE = Path("05_Книги/Список чтения.md")

# Alternate titles in the original list. The visible link uses the exact
# title of the work or part actually used by the chapter.
TITLE_ALIASES = {
    "По направлению к Свану": "В поисках утраченного времени",
    "Банальность зла: Эйхман в Иерусалиме": "Банальность зла",
    "Две концепции свободы": "Два понимания свободы",
    "Исследование о природе и причинах богатства народов": "Богатство народов",
    "Лунь юй (Беседы и суждения)": "Лунь юй",
    "Politics Among Nations": "Политические отношения между нациями",
    "Основоположение к метафизике нравов": "Основоположение метафизики нравов",
    "Второй трактат о правлении": "Два трактата о правлении",
    "К генеалогии морали": "Генеалогия морали",
    "Логика коллективного действия": "Логика коллективных действий",
    "Столкновение цивилизаций и преобразование мирового порядка": "Столкновение цивилизаций",
}
AUTHOR_ALIASES = {
    "Генри Киссинджер и др.": "Генри Киссинджер",
    "Нассим Талеб": "Нассим Николас Талеб",
    "Самуэль Хантингтон": "Сэмюэл Хантингтон",
    "Федералист": "Александр Гамильтон, Джеймс Мэдисон и Джон Джей",
    "Ибн Хальдун": "Ибн Халдун",
    "Эрвинг Гоффман": "Эрвинг Гофман",
    "Мансур Олсон": "Манкур Олсон",
}


# Works used in chapters for titles left unspecified in the original entries.
UNTITLED_READING = {
    "Шекспир — «Гамлет», «Макбет», «Король Лир», «Буря», исторические хроники": ("Ричард II",),
    "**Шеллинг** — общее представление": ("Философские исследования о сущности человеческой свободы",),
    "**Роберт Каро** — «Власть» (биография Линдона Джонсона)": ("Master of the Senate",),
    "Хорхе Луис Борхес — рассказы": ("Пьер Менар, автор «Дон Кихота»",),
    "Бродский — стихи и «Нобелевская лекция»": ("Не выходи из комнаты…",),
    "**Джордж Кеннан** — «Длинная телеграмма», мемуары": ("Мемуары, 1925–1950",),
    "**Джордж Кеннан** — мемуары": ("Мемуары, 1925–1950",),
    "**Никлас Луман** — общее представление о теории систем": ("Социальные системы",),
    "**Леопольд фон Ранке** — методология (общее представление)": ("Истории романских и германских народов",),
    "Достоевский — полное собрание романов (если не прочитано ранее)": ("Братья Карамазовы", "Преступление и наказание"),
    "Чехов — рассказы и пьесы": ("Студент", "Вишнёвый сад"),
    "**Ли Куан Ю** — мемуары (если не прочитано)": ("Из третьего мира в первый",),
}


def normalize(text):
    return " ".join(text.casefold().replace("ё", "е").split())


def referenced_books(entry, books):
    between_bold = re.match(r"\*\*([^*]+)\*\*", entry)
    label = between_bold[1] if between_bold else entry.partition(" — ")[0]
    subject = normalize(AUTHOR_ALIASES.get(label, label))
    titles = {normalize(value) for value in re.findall(r"«([^»]+)»", entry)}
    titles.update(normalize(work) for work in UNTITLED_READING.get(entry, ()))
    for book in books:
        author = normalize(book["author"])
        title = book["title"]
        exact_title = normalize(title)
        if not author and subject == exact_title:
            yield book
        elif author and subject in (author, author.split()[-1], *re.split(r", | и ", author)):
            if exact_title in titles or normalize(TITLE_ALIASES.get(title, title)) in titles:
                yield book


def inline(text):
    escaped = escape(text)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)


def read_parts(text):
    parts = []
    for line in text.splitlines():
        if line.startswith("## МЕТОДОЛОГИЯ "):
            break
        heading = re.fullmatch(r"## ЧАСТЬ ([IVX]+)\. (.+)", line)
        if heading:
            number, title = heading.groups()
            parts.append((number, title, []))
        elif parts and line.strip() not in ("", "---"):
            parts[-1][2].append(line)
    if not parts or any(not lines for _, _, lines in parts):
        raise ValueError(f"{PLAN_SOURCE}: expected reading sections with bibliography entries")
    if len({number for number, _, _ in parts}) != len(parts):
        raise ValueError(f"{PLAN_SOURCE}: repeated part numbers")
    return parts


def reading_plan_html(vault, books, public_base):
    parts = read_parts((vault / PLAN_SOURCE).read_text(encoding="utf-8-sig"))
    nav = []
    sections = []
    row_count = 0
    linked_rows = 0
    for number, title, lines in parts:
        anchor = "part-" + number.lower()
        display_title = title[:1] + re.sub(r"[А-ЯЁ]+", lambda word: word[0].lower(), title[1:])
        name = f"{number}. {display_title}"
        nav.append(f'<li><a href="#{anchor}">{escape(name)}</a></li>')
        section = [f'<section id="{anchor}" aria-labelledby="{anchor}-title">',
                   f'<h2 id="{anchor}-title">{escape(name)}</h2>']
        list_open = False
        for line in lines:
            if line.startswith("- "):
                if not list_open:
                    section.append("<ul>")
                    list_open = True
                entry = line[2:]
                row_count += 1
                matches = list(referenced_books(entry, books))
                section.append("<li>" + inline(entry))
                if matches:
                    linked_rows += 1
                    links = " · ".join(f'<a href="./#book-{book["id"]}">{escape(book["title"])}</a>' for book in matches)
                    section.append(f'<div class="plan-coverage">Разборы в главах · {links}</div>')
                section.append("</li>")
                continue
            if list_open:
                section.append("</ul>")
                list_open = False
            if line.startswith("### "):
                section.append(f'<h3>{inline(line[4:])}</h3>')
            else:
                section.append(f'<p>{inline(line.removeprefix("> "))}</p>')
        if list_open:
            section.append("</ul>")
        section.append("</section>")
        sections.extend(section)

    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Исходный список чтения — Элитный гуманитарий</title>
<meta name="description" content="Список чтения по двенадцати темам и ссылки на фрагменты, разобранные в энциклопедии.">
<link rel="canonical" href="{public_base}{PLAN_PATH}">
<link rel="icon" href="icons/atlas.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
<script>try {{
  const theme = localStorage.getItem('eg-theme') || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  document.documentElement.dataset.theme = theme;
}} catch {{}}</script>
<style>
.plan-header a,.plan-jumps a,.plan-coverage a {{display:inline-flex;align-items:center;min-height:44px}}
.plan-intro {{max-width:62ch}}
.plan-body {{display:grid;grid-template-columns:minmax(0,1fr);gap:clamp(1.5rem,5vw,4rem);align-items:start}}
.plan-jumps {{display:block;margin:0;padding:0}}
.plan-jumps summary {{display:list-item;align-content:center;min-height:44px;font-weight:650}}
.plan-jumps nav {{display:block}}
.plan-jumps ol {{margin:0;padding:0;list-style:none}}
.plan-jumps a {{line-height:1.35}}
.plan-body h2 {{font:700 clamp(1.4rem,3.8vw,2.1rem)/1.18 Literata,Georgia,serif}}
.plan-body h3 {{font:700 1.05rem/1.35 Inter,system-ui,sans-serif}}
.plan-body section {{scroll-margin-top:1rem;border-top:1px solid var(--line);margin:0 0 2.4rem}}
.plan-body section ul {{padding-inline-start:1.35rem}}
.plan-body section li {{margin-block:.55rem;overflow-wrap:anywhere}}
.plan-coverage {{font-size:.9rem;color:var(--muted)}}
.plan-coverage a {{color:var(--accent);text-underline-offset:.16em}}
@media(min-width:850px) {{
  .plan-body {{grid-template-columns:minmax(13rem,1fr) minmax(0,3fr)}}
  .plan-jumps {{position:sticky;top:1.2rem;max-height:calc(100vh - 2.4rem);overflow:auto}}
}}
</style>
</head>
<body>
<a class="skip" href="#plan-main">К списку чтения</a>
<header class="plan-header">
<a class="brand" href="./"><span>Элитный гуманитарий</span></a>
<a href="./#library">← Библиотека</a>
</header>
<main id="plan-main" tabindex="-1">
<h1 class="screen-title">Исходный список чтения</h1>
<p class="plan-intro">{row_count} позиций в {len(parts)} частях. У {linked_rows} позиций есть ссылки на использованные в главах фрагменты. Одна позиция может включать несколько произведений.</p>
<div class="plan-body">
<details class="plan-jumps"><summary>Части списка</summary>
<nav aria-label="Части списка"><ol>{''.join(nav)}</ol></nav></details>
<div>{chr(10).join(sections)}</div>
</div>
</main>
<script>if (matchMedia('(min-width: 850px)').matches) document.querySelector('.plan-jumps').open = true;</script>
</body>
</html>
"""

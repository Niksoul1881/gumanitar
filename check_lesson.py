from pathlib import Path
import argparse
import collections
import csv
import re
import sys
from chapter_catalogue import load_catalogue, STAGE, _list, _scalar

ROOT = Path(__file__).resolve().parent
VAULT = ROOT / "vault"
WORD = re.compile(r"[^\W\d_]+(?:[-–][^\W\d_]+)*")

# O-10 is the approved lesson benchmark: the five original graphs and three
# supplemental diagrams all carry distinct teaching information. Do not waive
# the general limit for another chapter or a changed set of illustrations.
O10_GRAPHS = [
    "O-10-fig1-ravnovesie.svg", "O-10-fig2-sdvigi.svg",
    "O-10-fig3-potolok.svg", "O-10-fig4-elastichnost.svg",
    "O-10-fig5-yaytsa-bls.svg",
]
O10_VISUAL_REASON = "O-10: five benchmark graphs plus three supplemental diagrams"
TASK = re.compile(r"(?m)^\*\*Задание (\d+)\.\*\*[ \t]*")
SOLUTION = re.compile(r"(?m)^>[ \t]*\[!success\]- [^\n]*\n((?:>[^\n]*(?:\n|\Z))*)")
EDITORIAL_LIST = re.compile(r"(?m)^(?:[-*+]|\d+[.)])[ \t]+\S")
HTML_COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)


def section(body, name):
    match = re.search(rf"(?ms)^## {name}(?=[\s:.]|$)[^\n]*\n(.*?)(?=^## |\Z)", body)
    return match[1] if match else ""


def practice_errors(body):
    parts = TASK.split(section(body, "Практика"))
    numbers = list(map(int, parts[1::2]))
    if numbers != list(range(1, 21)):
        return ["practice-numbering"]
    issues = []
    for number, content in zip(numbers, parts[2::2]):
        matches = list(SOLUTION.finditer(content))
        if len(matches) != 1:
            issues.append(f"practice-solution-count:{number}")
            continue
        match = matches[0]
        if not re.search(r'[^\W_]', content[:match.start()]):
            issues.append(f"practice-empty-condition:{number}")
        if not re.search(r'[^\W_]', match[1]):
            issues.append(f"practice-empty-solution:{number}")
    return issues


def visual_exception(id, body, count):
    if id != "O-10" or count != 8:
        return ""
    images = re.findall(r"^!\[[^\]]+\]\(([^)]+)\)", body, re.M)
    diagrams = re.findall(r"^ *\x60{3}mermaid\b", body, re.M)
    captions = re.findall(r"^\*Схема ([123])\.", body, re.M)
    return O10_VISUAL_REASON if images == O10_GRAPHS and len(diagrams) == 3 and captions == ["1", "2", "3"] else ""


def _topics(records):
    return {id: (r["title"], int(m[1]) if (m := STAGE.match(r["step"])) else None)
            for id, r in records.items()}


def catalogue():
    records, _, _, _ = load_catalogue(VAULT)
    return _topics(records)


def theory_word_count(body):
    """Count explanatory prose before practice, including theory after a debate."""
    headings = list(re.finditer(r"(?m)^##[ \t]+([^\n]+)\n", body))
    total = 0
    for index, match in enumerate(headings):
        title = re.sub(r"^(?:\d+[.)]|\(\d+\))[ \t]+", "", match[1])
        if re.match(r"^(?:Практика|Тренаж[её]р|Карточки|Самостоятельная работа)(?=[\s:.]|$)", title):
            break
        if re.match(r"^(?:Введение|Ты узнаешь|Спор|Где (?:это|в мире)|Образец записки)(?=[\s:.]|$)", title):
            continue
        end = headings[index + 1].start() if index + 1 < len(headings) else len(body)
        total += len(WORD.findall(body[match.end():end]))
    return total


def inspect(id, title, stage, path, topics, published):
    row = dict(id=id, title=title, words=0, theory_words=0, tasks=0, solutions=0,
               cards=0, figures=0, summary_points=0, faq_questions=0, visual_exception='', issues=[], editorial_issues=[])
    issues = row["issues"]
    if path is None:
        issues.append("missing-lesson")
        return row
    raw = path.read_text(encoding="utf-8-sig")
    match = re.match(r"\A---\n(.*?)\n---\n", raw, re.S)
    meta = {}
    if not match:
        issues.append("missing-frontmatter")
    else:
        for key, value in re.findall(r"^([^:\n #]+):[ \t]*(.*)$", match[1], re.M):
            if key in meta:
                issues.append("duplicate-key:" + key)
            meta[key] = value.strip()
    body = HTML_COMMENT.sub('', raw[match.end():] if match else raw)
    for key in ("id", "длительность", "ступень", "проверен", "следующий_урок", "теги", "статус_источников"):
        if key not in meta:
            issues.append("missing-field:" + key)
    for key, parse in (("теги", _list), ("статус_источников", _scalar)):
        if key in meta:
            try:
                value = parse(meta[key])
                if key == "статус_источников":
                    if not isinstance(value, str) or not value.strip() or value in {">", ">-", "|", "|-", "null", "~"}:
                        raise ValueError("expected a descriptive scalar")
                elif not value:
                    raise ValueError("at least one tag is required")
            except (TypeError, ValueError):
                issues.append("invalid-field:" + key)
    if "id" in meta and meta["id"].strip("'\"") != id:
        issues.append("wrong-id")
    if "след_урок" in meta:
        issues.append("legacy-next-key")
    next_id = meta.get("следующий_урок", "").split("#", 1)[0].strip().strip('"\'')
    if re.fullmatch(r"[A-Z]+-\d+", next_id):
        called_next = set(re.findall(r"(?m)^[ \t]*- Дальше по маршруту — \[\[([A-Z]+-\d+)\]\]\.[ \t]*$", body))
        for ref in sorted(called_next - {next_id}):
            issues.append("route-label-conflict:" + ref)
    if "длительность" in meta and not re.fullmatch(r"[1-9]\d*(?:\s+#.*)?",meta["длительность"]):
        issues.append("invalid-duration")
    if stage is not None and "ступень" in meta and meta["ступень"].split("#")[0].strip() != str(stage):
        issues.append("wrong-stage")
    if "проверен" in meta and not re.fullmatch(r"(?:true|false)(?:\s+#.*)?",meta["проверен"]):
        issues.append("invalid-review-flag")
    if meta.get("проверен") == "true" and "[ПРОВЕРИТЬ" in body:
        issues.append("verified-with-open-flags")
    for ref in sorted(set(re.findall(r"\[\[([A-Z]+-\d+)(?:\|[^\]]+)?\]\]", body))):
        if ref not in topics:
            issues.append("unknown-wikilink:" + ref)
        elif ref not in published:
            issues.append("unwritten-wikilink:" + ref)
    for name in re.findall(r"^!\[[^\]]+\]\(([^)]+)\)",body,re.M):
        if "://" not in name and not (path.parent / name).is_file():
            issues.append("missing-asset:" + name)
    if re.search(r"^ *~~~mermaid\b",body,re.M):
        issues.append("mermaid-fence")
    row["figures"]=len(re.findall(r"^!\[|^ *\x60{3}mermaid\b|^ *~~~mermaid\b",body,re.M))
    # Count captioned comparison tables, which the master prompt also treats as visuals.
    row["figures"] += len(re.findall(r"(?m)^\|[^\n]*\|\n\n?\*?(?:Рис\.|Таблица)\s*\d+",body))
    row["tasks"]=len(re.findall(r"^\*\*Задание \d+\.\*\*",body,re.M))
    row["solutions"]=len(re.findall(r"^> \[!success\]- ",body,re.M))
    row["cards"]=len(re.findall(r"^- .+ :: .+",body,re.M))
    if row["tasks"] != 20 or row["solutions"] != 20:
        issues.append("check-practice")
    issues.extend(practice_errors(body))
    row["summary_points"] = len(EDITORIAL_LIST.findall(section(body, "Главное запомнить")))
    if not 8 <= row["summary_points"] <= 10:
        row["editorial_issues"].append("summary-outside-8-10-points")
    questions = re.findall(r"(?m)^[ \t]*(?:(?:\d+[.)]|-)[ \t]+)?\*\*[^*\n]+\?\*\*", section(body, "Частые вопросы"))
    row["faq_questions"] = len(questions)
    if not 4 <= row["faq_questions"] <= 6:
        row["editorial_issues"].append("faq-outside-4-6-questions")
    if not 8 <= row["cards"] <= 10:
        issues.append("check-cards")
    row["visual_exception"] = visual_exception(id, body, row["figures"])
    if not 4 <= row["figures"] <= 7 and not row["visual_exception"]:
        issues.append("check-visuals")
    cleaned = re.sub(r"(?ms)^ *(\x60{3}|~{3})[^\n]*\n.*?^ *\1[ \t]*$", "", body)
    cleaned = re.sub(r"(?m)^\s*!?\[[^\n]*\]\([^)\n]+\)\s*$|^\s*\|.*$", "", cleaned)
    cleaned = re.sub(r"https?://[^\s)]+", "", cleaned)
    report_title = "Отчёт о проверке"
    headings = re.findall(r"(?m)^##[ \t]+(.+?)[ \t]*$", cleaned)
    if headings.count(report_title) != 1 or headings[-1:] != [report_title]:
        row["editorial_issues"].append("review-report-not-final")
    elif not WORD.search(section(cleaned, report_title)):
        row["editorial_issues"].append("review-report-empty")
    row["words"]=len(WORD.findall(cleaned))
    row["theory_words"] = theory_word_count(cleaned)
    short_lesson = id.startswith("O-") or bool(re.search(r"практикум", title, re.I))
    floor, ceiling = (2500, 4500) if short_lesson else (4500, 7500)
    # The expanded O-10 is the approved benchmark and uses the main-lesson ceiling.
    if id == "O-10":
        ceiling = 7500
    if row["words"] < floor:
        issues.append("below-prompt-length")
    if row["words"] > ceiling:
        issues.append("above-prompt-length")
    if row["theory_words"]<1000:
        issues.append("thin-theory-review")
    return row

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids",nargs="*")
    parser.add_argument("--csv",type=Path)
    parser.add_argument("--strict",action="store_true",help="fail on numeric or structural flags")
    parser.add_argument("--editorial",action="store_true",help="also fail on separately reported editorial checklist flags")
    args=parser.parse_args()
    records, _, _, files = load_catalogue(VAULT)
    topics = _topics(records)
    unknown=set(args.ids)-topics.keys()
    if unknown:
        parser.error("unknown ID: "+", ".join(sorted(unknown)))
    rows=[inspect(id,*topics[id],files.get(id),topics,files) for id in (args.ids or topics)]
    counts=collections.Counter(issue.split(":")[0] for r in rows for issue in r["issues"])
    editorial_counts = collections.Counter(issue for r in rows for issue in r["editorial_issues"])
    if args.csv:
        with args.csv.open("w",encoding="utf-8-sig",newline="") as out:
            writer=csv.DictWriter(out,fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(dict(r, issues="; ".join(r["issues"]),
                                  editorial_issues="; ".join(r["editorial_issues"])) for r in rows)
    print(f"{len(rows)} topics, {sum(r['id'] in files for r in rows)} Markdown lessons")
    print(", ".join(f"{key}={value}" for key,value in counts.most_common()) or "No numeric or format flags")
    if editorial_counts:
        print("Editorial checklist:", ", ".join(f"{key}={value}" for key,value in editorial_counts.most_common()))
    for row in rows:
        if row['visual_exception']:
            print('Documented visual exception:', row['visual_exception'])
        if row["id"] == "O-10" and 4500 < row["words"] <= 7500:
            print("Documented word-count exception: O-10 is the expanded approved benchmark")
    if args.ids:
        for row in rows:
            print(row)
    return int((args.strict and bool(counts)) or (args.editorial and bool(counts or editorial_counts)))

if __name__=="__main__":
    sys.exit(main())

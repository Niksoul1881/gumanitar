"""Works already cited in the encyclopedia and the chapters that use them."""
import hashlib
import unicodedata

COVERAGE_REFS = {
    ("Фрэнк Найт", "Risk, Uncertainty, and Profit"): ["KNIGHT-RISK-UNCERTAINTY"],
    ("OpenStax", "Psychology 2e"): ["OPENSTAX-PSY-HISTORY", "OPENSTAX-PERCEPTION", "OPENSTAX-MEM-FUNCTION", "OPENSTAX-MOTIVATION", "OPENSTAX-EMOTION", "OPENSTAX-TRAIT-THEORISTS", "OPENSTAX-LIFE-INTRO", "OPENSTAX-LIFE-WHAT", "OPENSTAX-LIFE-THEORIES", "OPENSTAX-STRESS-WHAT", "OPENSTAX-STRESS-REGULATION", "OPENSTAX-OBEDIENCE", "OPENSTAX-PREJUDICE"],
    ("Мигель Эрнан и Джеймс Робинс", "Causal Inference: What If"): ["WHATIF", "HERNAN-ROBINS-WHATIF"],
    ("Полибий", "Всеобщая история"): ["UCHICAGO-POLYBIUS-6"],
    ("Аристотель", "Риторика"): ["ARISTOTLE-RHETORIC-I", "ARISTOTLE-RHETORIC-III"],
    ("Аристотель", "Поэтика"): ["ARISTOTLE-POETICS-I", "ARISTOTLE-POETICS-II"],
    ("Адам Смит", "Исследование о природе и причинах богатства народов"): ["SMITH-WEALTH", "SMITH-DIVISION-LABOUR"],
    ("Карл Маркс", "Капитал"): ["MARX-CAPITAL-7", "MARX-CAPITAL-III-52"],
    ("Джон Мейнард Кейнс", "Общая теория занятости, процента и денег"): ["KEYNES-DEMAND"],
    ("Макс Вебер", "Политика как призвание"): ["WEBER-VOCATION"],
    ("Макс Вебер", "Хозяйство и общество"): ["WEBER-CLASS-STATUS-PARTY"],
    ("", "Конституция США"): ["NARA-CONSTITUTION"],
    ("", "Декларация прав человека и гражданина"): ["ELYSEE-DDHC"],
    ("", "Всеобщая декларация прав человека"): ["UN-UDHR"],
    ("", "Устав ООН"): ["UN-CHARTER", "UN-CHARTER-CHAPTER-VII", "UN-CHARTER-1945"],
    ("Джордж Оруэлл", "1984"): ["ORWELL-1984-PGA"],
    ("Евгений Замятин", "Мы"): ["ZAMYATIN-WE-4"],
    ("Фукидид", "История Пелопоннесской войны"): ["PERSEUS-THUCYDIDES-1-87"],
    ("Конфуций", "Лунь юй (Беседы и суждения)"): ["COLUMBIA-ANALECTS-2-3", "CTEXT-ANALECTS-WEI-ZHENG"],
    ("Мэн-цзы", "Мэн-цзы"): ["CTEXT-MENGZI-LIANG-II"],
    ("Джон Ролз", "Теория справедливости"): ["RAWLS-THEORY-JUSTICE-1971"],
    ("Эрвинг Гофман", "Представление себя другим в повседневной жизни"): ["S02-REV-03"],
    ("Гёста Эспинг-Андерсен", "The Three Worlds of Welfare Capitalism"): ["ESPING-ANDERSEN-1990-WORLDS"],
    ("Ваэль Халляк", "An Introduction to Islamic Law"): ["X18-HALLAQ-INTRO"],
    ("Ваэль Халляк", "A History of Islamic Legal Theories"): ["X18-HALLAQ-LEGAL-THEORIES"],
    ("Джон Айкенберри", "After Victory"): ["X21-DOCUMENT-03"],
    ("Орнит Шани", "How India Became Democratic"): ["SHANI-INDIA-DEMOCRATIC-BOOK"],
    ("Ганс Моргентау", "Politics Among Nations"): ["G16-REV-REF-01"],
    ("Лев Толстой", "После бала"): ["TOLSTOY-AFTER-BALL"],
}


def book_catalogue(source_by_id, areas, records):
    books = {}
    for (author, title), refs in COVERAGE_REFS.items():
        key = unicodedata.normalize("NFC", author).casefold().replace("ё", "е").strip(), unicodedata.normalize("NFC", title).casefold().replace("ё", "е").strip()
        slug = hashlib.sha256("\0".join(key).encode("utf-8")).hexdigest()[:12]
        lessons = sorted({id for src in refs for id in source_by_id[src]["coverage"]})
        blocks = list(dict.fromkeys(areas[records[id]["area"]] for id in lessons))
        books[key] = {"id": slug, "author": author, "title": title, "blocks": blocks, "notes": [],
                      "sources": refs, "chapters": lessons}
    assert all(b["chapters"] for b in books.values())
    return list(books.values())

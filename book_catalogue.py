"""Works already cited in the encyclopedia and the chapters that use them."""
import hashlib
import unicodedata

COVERAGE_REFS = {
    ("Фрэнк Найт", "Risk, Uncertainty, and Profit"): ["KNIGHT-RISK-UNCERTAINTY"],
    ("OpenStax", "Psychology 2e"): ["OPENSTAX-PSY-HISTORY", "OPENSTAX-PERCEPTION", "OPENSTAX-MEM-FUNCTION", "OPENSTAX-MOTIVATION", "OPENSTAX-EMOTION", "OPENSTAX-TRAIT-THEORISTS", "OPENSTAX-LIFE-INTRO", "OPENSTAX-LIFE-WHAT", "OPENSTAX-LIFE-THEORIES", "OPENSTAX-STRESS-WHAT", "OPENSTAX-STRESS-REGULATION", "OPENSTAX-OBEDIENCE", "OPENSTAX-PREJUDICE"],
    ("Мигель Эрнан и Джеймс Робинс", "Causal Inference: What If"): ["WHATIF", "HERNAN-ROBINS-WHATIF"],
    ("Полибий", "Всеобщая история"): ["UCHICAGO-POLYBIUS-6"],
    ("Плутарх", "Сравнительные жизнеописания"): ["H06-PLUTARCH-AGIS"],
    ("Геродот", "История"): ["H06-HERODOTUS-III-80-82"],
    ("Аристотель", "Риторика"): ["ARISTOTLE-RHETORIC-I", "R01-REV-REF-01", "R09-REV-REF-02", "ARISTOTLE-RHETORIC-III"],
    ("Аристотель", "Поэтика"): ["ARISTOTLE-POETICS-I", "ARISTOTLE-POETICS-II"],
    ("Адам Смит", "Исследование о природе и причинах богатства народов"): ["SMITH-WEALTH", "SMITH-DIVISION-LABOUR", "SMITH-WEALTH-MARKET-PRICE"],
    ("Карл Маркс", "Капитал"): ["E31-REV-03", "MARX-CAPITAL-7", "F19-REV-REF-05", "MARX-CAPITAL-III-52"],
    ("Джон Мейнард Кейнс", "Общая теория занятости, процента и денег"): ["KEYNES-DEMAND", "E15-REV-REF-01"],
    ("Макс Вебер", "Политика как призвание"): ["WEBER-VOCATION"],
    ("Макс Вебер", "Хозяйство и общество"): ["WEBER-CLASS-STATUS-PARTY"],
    ("", "Конституция США"): ["NARA-CONSTITUTION"],
    ("", "Декларация прав человека и гражданина"): ["ELYSEE-DDHC"],
    ("", "Всеобщая декларация прав человека"): ["UN-UDHR"],
    ("", "Устав ООН"): ["UN-CHARTER", "UN-CHARTER-CHAPTER-VII", "UN-CHARTER-1945"],
    ("Джордж Оруэлл", "1984"): ["ORWELL-1984-PGA"],
    ("Евгений Замятин", "Мы"): ["ZAMYATIN-WE-4"],
    ("Фукидид", "История Пелопоннесской войны"): ["G03-THUCYDIDES-123", "PERSEUS-THUCYDIDES-1-87"],
    ("Конфуций", "Лунь юй (Беседы и суждения)"): ["COLUMBIA-ANALECTS-2-3", "CTEXT-ANALECTS-WEI-ZHENG"],
    ("Мэн-цзы", "Мэн-цзы"): ["CTEXT-MENGZI-LIANG-II"],
    ("Джон Ролз", "Теория справедливости"): ["RAWLS-THEORY-JUSTICE-1971", "F16-REV-REF-05"],
    ("Эрвинг Гофман", "Представление себя другим в повседневной жизни"): ["S02-REV-03"],
    ("Гёста Эспинг-Андерсен", "The Three Worlds of Welfare Capitalism"): ["ESPING-ANDERSEN-1990-WORLDS"],
    ("Ваэль Халляк", "An Introduction to Islamic Law"): ["X18-HALLAQ-INTRO"],
    ("Ваэль Халляк", "A History of Islamic Legal Theories"): ["X18-HALLAQ-LEGAL-THEORIES"],
    ("Джон Айкенберри", "After Victory"): ["X21-DOCUMENT-03"],
    ("Орнит Шани", "How India Became Democratic"): ["SHANI-INDIA-DEMOCRATIC-BOOK"],
    ("Ганс Моргентау", "Politics Among Nations"): ["G16-REV-REF-01"],
    ("Лев Толстой", "После бала"): ["TOLSTOY-AFTER-BALL"],
    ("Данте", "Божественная комедия"): ["L10-REV-REF-01"],
    ("Роберт Нозик", "Анархия, государство и утопия"): ["F18-REV-REF-04"],
    ("Жан-Поль Сартр", "Экзистенциализм — это гуманизм"): ["F29-REV-REF-07"],
    ("Мартин Хайдеггер", "Бытие и время"): ["F29-REV-REF-06"],
    ("Эмиль Дюркгейм", "О разделении общественного труда"): ["S07-REV-05"],
    ("Олдос Хаксли", "О дивный новый мир"): ["HUXLEY-BNW-2"],
    ("Иван Тургенев", "Отцы и дети"): ["L12-REV-REF-01"],
    ("Аристотель", "Никомахова этика"): ["F13-REF-03", "F10-REF-04", "F10-REF-05"],
    ("Платон", "Государство"): ["F24-REV-REF-05"],
    ("Рене Декарт", "Размышления о первой философии"): ["F04-REF-05", "F27-REV-REF-06"],
    ("Джон Локк", "Опыт о человеческом разумении"): ["F05-REF-10", "F09-REF-09"],
    ("Дэвид Юм", "Трактат о человеческой природе"): ["F01-ARG-01"],
    ("Дэвид Юм", "Исследование о человеческом познании"): ["F27-REV-REF-07"],
    ("Иммануил Кант", "Критика чистого разума"): ["F05-REF-09"],
    ("Иммануил Кант", "Основоположение к метафизике нравов"): ["F10-REF-07"],
    ("Томас Гоббс", "Левиафан"): ["F15-REV-REF-01"],
    ("Джон Локк", "Второй трактат о правлении"): ["F15-REV-REF-02"],
    ("Жан-Жак Руссо", "Об общественном договоре"): ["F15-REV-REF-03"],
    ("Шарль Монтескьё", "О духе законов"): ["P07-REV-REF-04"],
    ("Георг Вильгельм Фридрих Гегель", "Феноменология духа"): ["F28-REV-REF-06"],
    ("Георг Вильгельм Фридрих Гегель", "Философия права"): ["F28-REV-REF-07"],
    ("Артур Шопенгауэр", "Мир как воля и представление"): ["F28-REV-REF-08"],
    ("Фридрих Ницше", "К генеалогии морали"): ["F28-REV-REF-09"],
    ("Карл Поппер", "Нищета историцизма"): ["F20-POPPER-POVERTY-HISTORICISM"],
    ("Макс Вебер", "Три чистых типа легитимного господства"): ["P02-REV-REF-04"],
    ("Донелла Медоуз", "Thinking in Systems: A Primer"): ["O08-MEADOWS-BALANCING-LOOPS"],
    ("Нассим Николас Талеб", "Чёрный лебедь"): ["M13-TALEB-NARRATIVE-FALLACY"],
    ("Нассим Николас Талеб", "Антихрупкость"): ["M16-TALEB-ANTIFRAGILE"],
    ("Сэмюэл Хантингтон", "Столкновение цивилизаций и преобразование мирового порядка"): ["A13-HUNTINGTON-SCENARIOS"],
    ("Гомер", "Илиада"): ["L05-REV-REF-02"],
    ("Гомер", "Одиссея"): ["L09-REV-REF-02"],
    ("Софокл", "Антигона"): ["L09-REV-REF-01"],
    ("Софокл", "Царь Эдип"): ["L09-REV-REF-03", "L09-REV-REF-04"],
    ("Николай Гоголь", "Мёртвые души"): ["RVB-GOGOL-DEAD-SOULS-XI", "RVB-GOGOL-DEAD-SOULS-VOL-6"],
    ("Николай Гоголь", "Ревизор"): ["L05-REV-REF-04"],
    ("Фома Аквинский", "Сумма теологии"): ["F26-REV-REF-06", "F26-REV-REF-07"],
    ("Еврипид", "Медея"): ["L04-EURIPIDES-MEDEA-CHS"],
    ("Уильям Шекспир", "Гамлет"): ["L10-REV-REF-06"],
    ("Александр Пушкин", "Евгений Онегин"): ["L05-REV-REF-05"],
    ("Фёдор Достоевский", "Преступление и наказание"): ["DOST-CRIME-6-8"],
    ("Лев Толстой", "Анна Каренина"): ["L11-REV-REF-04"],
    ("Антон Чехов", "Студент"): ["L07-REV-REF-01"],
    ("Антон Чехов", "Вишнёвый сад"): ["CHEKHOV-ORCHARD-1", "L22-REV-REF-08", "L22-REV-REF-02"],
    ("Антон Чехов", "Остров Сахалин"): ["FEB-CHEKHOV-SAKHALIN-III"],
    ("", "Решение Верховного суда США по делу Burdine"): ["P10-USREPORTS-BURDINE"],
    ("", "Правила ООН о регистрации и публикации международных договоров"): ["P10-UN-REGISTRATION-ART11"],
}


def book_catalogue(source_by_id, areas, records):
    books = {}
    for (author, title), refs in COVERAGE_REFS.items():
        key = unicodedata.normalize("NFC", author).casefold().replace("ё", "е").strip(), unicodedata.normalize("NFC", title).casefold().replace("ё", "е").strip()
        slug = hashlib.sha256("\0".join(key).encode("utf-8")).hexdigest()[:12]
        coverage = {id: dict(sorted(source_by_id[id]["coverage"].items())) for id in refs}
        lessons = sorted({chapter for notes in coverage.values() for chapter in notes})
        blocks = list(dict.fromkeys(areas[records[id]["area"]] for id in lessons))
        books[key] = {"id": slug, "author": author, "title": title, "blocks": blocks, "notes": [],
                      "sources": refs, "chapters": lessons, "coverage": coverage}
    assert all(b["chapters"] for b in books.values())
    return list(books.values())

from pathlib import Path
from xml.sax.saxutils import escape

def plot(name,title,description,rows,foot):
    h=105+85*len(rows)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{h}" viewBox="0 0 720 {h}" role="img" aria-labelledby="title description">',
           f'<title id="title">{escape(title)}</title>',f'<desc id="description">{escape(description)}</desc>',
           f'<rect width="720" height="{h}" rx="16" fill="#fbfaf6"/>','<g fill="#202c39" font-family="system-ui, sans-serif">',
           f'<text x="30" y="46" font-size="26" font-weight="700">{escape(title)}</text>']
    for i,(tag,label,note) in enumerate(rows):
        y=65+85*i
        parts.extend([f'<rect x="30" y="{y}" width="660" height="75" rx="8" fill="{("#e7f2ef","#edf0f7")[i%2]}"/>',
                      f'<text x="48" y="{y+25}" font-size="17" font-weight="700" fill="#286e68">{escape(tag)}</text>',
                      f'<text x="239" y="{y+25}" font-size="19" font-weight="700">{escape(label)}</text>',
                      f'<text x="48" y="{y+54}" font-size="18">{escape(note)}</text>'])
    parts.append(f'<text x="30" y="{h-18}" font-size="16">{escape(foot)}</text></g></svg>')
    Path(__file__).with_name(name).write_text("\n".join(parts)+"\n",encoding="utf-8")

plot("G-02-fig3-crisis-dialogue.svg","От кризиса к двум разным соглашениям",
     "Карибский кризис, затем меморандум о связи, затем соглашение об инцидентах.",
     [("Октябрь 1962","Карибский кризис","Трудность подтвердить смысл сообщений во время кризиса."),
      ("20 июня 1963","Меморандум, Женева","Договорённость о прямой связи между правительствами."),
      ("25 мая 1972","Соглашение, Москва","Обмен информацией об инцидентах и консультации.")],
     "Схема показывает порядок, а не длительность промежутков.")
plot("G-02.svg","Как возникает петля тревоги",
     "Сторона А действует, Б интерпретирует и отвечает, А воспринимает новый сигнал.",
     [("Шаг 1","А меняет меру","Своё действие она видит как защиту."),
      ("Шаг 2","Б узнаёт и толкует","Намерение А для неё не установлено."),
      ("Шаг 3","Б отвечает","А получает новый сигнал и может снова изменить решение.")],
     "Обратная связь: новый ответ Б может снова изменить решение А.")

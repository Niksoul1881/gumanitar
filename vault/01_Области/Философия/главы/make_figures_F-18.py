"""Original diagram grounded in Uber BV v Aslam [2021] UKSC 5, §§93–101."""
from pathlib import Path
from html import escape
import sys
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("F-18-fig6-uber-control.svg")
rows=[
("Цена поездки","Приложение назначает тариф","§ 94"),
("Условия сотрудничества","Платформа задаёт условия","§ 95"),
("Принятие заказов","Отказы могли ограничить доступ","§§ 96–97"),
("Рейтинг","Оценки могли повлиять на допуск","§§ 98–99"),
("Связь с пассажиром","Ограничена рамками поездки","§ 100"),
]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="519" viewBox="0 0 640 519" role="img" aria-labelledby="title desc">','<title id="title">Uber v Aslam: пять наблюдений о контроле</title>','<desc id="desc">Тариф, условия, принятие заказов, рейтинг и связь с пассажиром в решении Верховного суда Великобритании.</desc>','<rect width="640" height="519" fill="#fffdfa"/>','<g font-family="system-ui,Segoe UI,Arial,sans-serif" fill="#203243">','<text x="30" y="46" font-size="26" font-weight="700">Как суд описал контроль платформы</text>','<text x="30" y="75" font-size="17" fill="#465a68">Uber v Aslam • Верховный суд Великобритании, 2021</text>']
for n,(label,meaning,para) in enumerate(rows):
 y=99+72*n
 svg.append(f'<rect x="30" y="{y}" width="580" height="61" rx="8" fill="#eef2f4"/>')
 svg.append(f'<rect x="38" y="{y+11}" width="39" height="39" rx="7" fill="#214d68"/>')
 svg.append(f'<text x="57.5" y="{y+38}" fill="#ffffff" text-anchor="middle" font-size="19" font-weight="700">{n+1}</text>')
 svg.append(f'<text x="94" y="{y+23}" font-size="18" font-weight="700">{escape(label)}</text>')
 svg.append(f'<text x="94" y="{y+46}" font-size="16">{escape(meaning)}</text>')
 svg.append(f'<text x="592" y="{y+35}" text-anchor="end" fill="#74401b" font-size="15" font-weight="700">{escape(para)}</text>')
svg+=['<text x="30" y="477" font-size="16" font-weight="650">Суд оценивал признаки вместе, не по балльной шкале.</text>','<text x="30" y="500" font-size="14" fill="#465a68">Источник: [2021] UKSC 5, пп. 93–101.</text>','</g></svg>']
out.write_text("\n".join(svg)+"\n",encoding="utf-8",newline="\n")

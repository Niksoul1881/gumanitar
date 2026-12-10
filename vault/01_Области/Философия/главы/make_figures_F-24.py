"""Evidence types for the Antikythera Mechanism; Freeth et al. (2006, 2021)."""
from pathlib import Path
from html import escape
import sys
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("F-24-fig6-antikythera.svg")
rows=[
("Сохранившееся","82 фрагмента, в них — 30 бронзовых шестерён.","Инвентаризация находки"),
("Восстановленное","Шкала сароса связывается с 223 лунными месяцами.","Надписи, шкала и система передач"),
("Предложенное","Есть модель утраченных передач передней части.","Реконструкция, а не найденный узел"),
]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="418" viewBox="0 0 640 418" role="img" aria-labelledby="title desc">','<title id="title">Три уровня знания об Антикитерском механизме</title>','<desc id="desc">Сохранившиеся фрагменты и шестерни, восстановленная шкала и предложенная модель частей механизма.</desc>','<rect width="640" height="418" fill="#fffdfa"/>','<g font-family="system-ui,Segoe UI,Arial,sans-serif" fill="#203243">','<text x="30" y="46" font-size="26" font-weight="700">Антикитерский механизм: три уровня</text>','<text x="30" y="76" font-size="17" fill="#465a68">Фрагменты и числа не заменяют аргумент реконструкции</text>']
for n,(label,meaning,action) in enumerate(rows):
 y=99+90*n
 color=["#214d68","#214d68","#975426"][n]
 svg.append(f'<rect x="30" y="{y}" width="580" height="79" rx="8" fill="#eef2f4"/>')
 svg.append(f'<rect x="38" y="{y+11}" width="40" height="40" rx="7" fill="{color}"/>')
 svg.append(f'<text x="58" y="{y+38}" fill="#ffffff" text-anchor="middle" font-size="19" font-weight="700">{n+1}</text>')
 svg.append(f'<text x="94" y="{y+24}" font-size="18" font-weight="700">{escape(label)}</text>')
 svg.append(f'<text x="94" y="{y+47}" font-size="16">{escape(meaning)}</text>')
 svg.append(f'<text x="94" y="{y+68}" font-size="14" font-weight="650" fill="{color}">{escape(action)}</text>')
svg+=['<text x="30" y="388" font-size="15" font-weight="650">Источники: Freeth и соавторы, 2006 и 2021.</text>','</g></svg>']
out.write_text("\n".join(svg)+"\n",encoding="utf-8",newline="\n")

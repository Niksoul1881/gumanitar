"""Original diagram inspired by GS1 GTIN Management Standard, §2.3."""
from pathlib import Path
from html import escape
import sys
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("F-22-fig6-product-identity.svg")
rows=[
("Витрина","«Кофе» может оставаться названием линейки.","Сгруппировать предложения","#214d68"),
("Склад","500 г и 450 г — разные торговые единицы.","Различить по GTIN","#975426"),
("Заказ","Конкретно обещанная и отгруженная пачка.","Сверить фасовку по записи","#214d68"),
]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="417" viewBox="0 0 640 417" role="img" aria-labelledby="title desc">','<title id="title">Три смысла слова «товар» в каталоге</title>','<desc id="desc">На витрине группируют по линейке, на складе различают торговые единицы, а в записи заказа сверяют фасовку.</desc>','<rect width="640" height="417" fill="#fffdfa"/>','<g font-family="system-ui,Segoe UI,Arial,sans-serif" fill="#203243">','<text x="30" y="46" font-size="26" font-weight="700">Где «тот же товар» меняет смысл</text>','<text x="30" y="76" font-size="17" fill="#465a68">Учебный пример: упаковка кофе меняется с 500 до 450 г</text>']
for n,(label,meaning,action,color) in enumerate(rows):
 y=99+90*n
 svg.append(f'<rect x="30" y="{y}" width="580" height="79" rx="8" fill="#eef2f4"/>')
 svg.append(f'<rect x="38" y="{y+11}" width="40" height="40" rx="7" fill="{color}"/>')
 svg.append(f'<text x="58" y="{y+38}" fill="#ffffff" text-anchor="middle" font-size="19" font-weight="700">{n+1}</text>')
 svg.append(f'<text x="94" y="{y+24}" font-size="18" font-weight="700">{escape(label)}</text>')
 svg.append(f'<text x="94" y="{y+47}" font-size="16">{escape(meaning)}</text>')
 svg.append(f'<text x="94" y="{y+68}" font-size="14" font-weight="650" fill="{color}">{escape(action)}</text>')
svg+=['<text x="30" y="380" font-size="15" font-weight="650">GTIN относится к торговой единице, не к каждой пачке.</text>','<text x="30" y="402" font-size="14" fill="#465a68">Правило нетто: GS1 GTIN Management Standard, раздел 2.3.</text>','</g></svg>']
out.write_text("\n".join(svg)+"\n",encoding="utf-8",newline="\n")

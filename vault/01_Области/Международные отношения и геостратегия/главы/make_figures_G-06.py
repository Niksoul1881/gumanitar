import csv
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
with (root/'G-06-milex-regions.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))

def num(v):
    return f'{v:g}'.replace('-', '−').replace('.', ',')
def chart():
    out=[]
    for i,r in enumerate(rows):
        y=168+i*58
        amount=float(r['spending_usd_billions_2025'])
        delta=float(r['real_change_pct_2024_to_2025'])
        estimated=r['uncertain_estimate']=='true'
        a_len=amount*.19
        dx=571
        x=dx if delta>=0 else dx+delta*8
        delta_label=('+' if delta>0 else '')+num(delta)
        fill='#8a3545' if delta<0 else '#30624e'
        bar='fill="#497289"' if not estimated else 'fill="url(#estimate)" stroke="#497289"'
        out.append(f'<text x="30" y="{y+17}" font-size="17">{escape(r["region"])}</text>')
        out.append(f'<rect x="217" y="{y}" width="{a_len:.1f}" height="22" rx="3" {bar}/><text x="{225+a_len:.1f}" y="{y+17}" font-size="17" font-weight="700">{num(amount)}{"*" if estimated else ""}</text>')
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{max(abs(delta)*8,1):.1f}" height="22" rx="3" fill="{fill}"/><text x="{x+abs(delta)*8+6 if delta>=0 else x-6:.1f}" y="{y+17}" text-anchor="{"start" if delta>=0 else "end"}" font-size="17" font-weight="700" fill="{fill}">{delta_label}</text>')
    return '\n'.join(out)
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="776" height="553" viewBox="0 0 776 553" role="img" aria-labelledby="h d">
<title id="h">Военные расходы в 2025 году: размер и темп по регионам</title>
<desc id="d">В Америках самый крупный объём, 1065 млрд долларов, и снижение на 6,6 процента в реальном выражении. В Европе объём 864 млрд и реальный прирост 14 процентов. Объём и темп показаны разными шкалами.</desc>
<defs><pattern id="estimate" width="7" height="7" patternUnits="userSpaceOnUse"><rect width="7" height="7" fill="#e1edf0"/><path d="M1 7L7 1" stroke="#7195a1"/></pattern></defs>
<rect width="776" height="553" rx="16" fill="#fbf8ee"/>
<g font-family="system-ui, sans-serif" fill="#203932">
<text x="30" y="46" font-size="25" font-weight="700">Где тратят больше и где расходы росли</text>
<text x="30" y="80" font-size="17">Военные расходы, данные SIPRI за 2025 год</text>
<text x="217" y="120" font-size="17" font-weight="700">Объём</text>
<text x="217" y="145" font-size="14">млрд текущих долл. США</text>
<text x="523" y="120" font-size="17" font-weight="700">Изменение с 2024 г.</text>
<text x="523" y="145" font-size="14">%, с поправкой на цены</text>
<path d="M217 158V441 M571 158V441" stroke="#a3aca4"/>
{chart()}
<text x="217" y="466" font-size="15" text-anchor="middle">0</text>
<text x="571" y="466" font-size="15" text-anchor="middle">0</text>
<text x="30" y="510" font-size="15">* Неопределённая оценка SIPRI. Охват регионов различается.</text>
<text x="30" y="532" font-size="14">Источник: SIPRI Military Expenditure Database, апрель 2026, таблица 2.</text>
</g></svg>
'''
(root/'G-06-fig3-milex-regions.svg').write_text(svg,encoding='utf-8')

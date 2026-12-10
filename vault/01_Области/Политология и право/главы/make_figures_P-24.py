from pathlib import Path
from xml.sax.saxutils import escape

def plot(name,title,subtitle,foot,rows,maxvalue,ticks,suffix):
    x0,w=230,455
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="740" height="310" viewBox="0 0 740 310" role="img" aria-labelledby="title description">',f'<title id="title">{escape(title)}</title>',f'<desc id="description">{escape("; ".join(label+" "+printed+suffix for label,_,printed in rows))}</desc>','<rect width="740" height="310" rx="18" fill="#fbfaf6"/>','<g font-family="system-ui, sans-serif" fill="#202c39">',f'<text x="30" y="46" font-size="26" font-weight="700">{escape(title)}</text>',f'<text x="30" y="76" font-size="19">{escape(subtitle)}</text>']
    for tick in ticks:
        x=x0+w*tick/maxvalue
        parts.append(f'<path d="M{x:.1f} 99V214" stroke="{("#6c7477" if not tick else "#dde2df")}"/><text x="{x:.1f}" y="237" text-anchor="middle" font-size="17">{tick}</text>')
    for i,(label,n,printed) in enumerate(rows):
        y=124+58*i
        color=("#536e94","#24796c")[i]
        parts.append(f'<text x="30" y="{y+7}" font-size="20">{escape(label)}</text><rect x="{x0}" y="{y-13}" width="{w*n/maxvalue:.2f}" height="26" rx="3" fill="{color}"/><text x="{x0+w*n/maxvalue+8:.1f}" y="{y+7}" font-size="19" font-weight="700">{printed}{suffix}</text>')
    parts.append(f'<text x="30" y="280" font-size="17">{escape(foot)}</text></g></svg>')
    Path(__file__).with_name(name).write_text("\n".join(parts)+"\n",encoding="utf-8")

# Addis Tax Initiative, Executive Summary, Freetown case, actual revenues.
plot("P-24-fig3-freetown.svg","Фритаун: поступления имущественного налога","Миллиарды номинальных леоне","Две кассовые точки, не оценка эффекта реформы",[("2017 год",4.25,"4,25"),("2020 год",15,"15")],17,[0,5,10,15],"")
# Weigel (2020), published QJE article, abstract, compliance.
plot("P-24-fig4-kananga.svg","Кананга: кто заплатил имущественный налог","Доля уплаты, %","Сравнение групп по назначению кампании",[("Контроль",0.1,"0,1"),("Кампания",11.6,"11,6")],14,[0,3,6,9,12]," %")

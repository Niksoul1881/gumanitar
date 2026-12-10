"""Plot WDI 2023 age/sex estimates (Japan and Niger), with denominator checks."""
from csv import DictReader
from pathlib import Path
here=Path(__file__).parent
with (here/"D-07-wdi.csv").open(newline="",encoding="utf-8") as f:
    rows=list(DictReader(f))
data={}
for r in rows:
    assert r["year"]=="2023"
    data.setdefault(r["country"],{})[r["age_group"]]=(int(r["male"]),int(r["female"]))
assert set(data)=={"JPN","NER"}
names={"JPN":"Япония","NER":"Нигер"}
def label(n):
    return f"{n:.1f}".replace(".",",")
def svg(title,subtitle,desc,h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="810" height="{h}" viewBox="0 0 810 {h}" role="img" aria-labelledby="t d">',
        f'<title id="t">{title}</title><desc id="d">{desc}</desc>',
        f'<rect width="810" height="{h}" rx="14" fill="#f3f6f1"/>',
        '<g font-family="system-ui, sans-serif" fill="#203936">',
        f'<text x="32" y="46" font-weight="700" font-size="29">{title}</text>',
        f'<text x="32" y="80" font-size="19">{subtitle}</text>']
def save(n,p):
    (here/n).write_bytes(("\n".join(p+['</g></svg>'])+"\n").encode())
p=svg("Один возрастной срез, две разные страны","Возраст и пол, доля населения страны · 2023 год",
      "Япония имеет большую старшую долю. У Нигера намного больше доля детей. Слева мужчины, справа женщины, все полосы на общей шкале.",610)
p += ['<text x="290" y="110" text-anchor="end" font-size="18" fill="#235c69">Мужчины</text><text x="514" y="110" font-size="18" fill="#885024">Женщины</text>']
for i,(country,groups) in enumerate(data.items()):
    origin=139+223*i
    assert set(groups)=={"0-14","15-64","65+"}
    total=sum(sum(pair) for pair in groups.values())
    p.append(f'<text x="30" y="{origin+8}" font-size="20" font-weight="700">{names[country]}</text>')
    for n in (0,10,20,30):
        xl,xr=368-7.9*n,442+7.9*n
        p.append(f'<path d="M{xl} {origin+23}v135M{xr} {origin+23}v135" stroke="#adbfba"/>')
        p.append(f'<text x="{xl}" y="{origin+178}" text-anchor="middle" font-size="15">{n}</text><text x="{xr}" y="{origin+178}" text-anchor="middle" font-size="15">{n}</text>')
    for j,key in enumerate(("65+","15-64","0-14")):
        y=origin+34+40*j
        a,b=(100*x/total for x in groups[key])
        p.append(f'<rect x="{368-7.9*a:.1f}" y="{y}" width="{7.9*a:.1f}" height="22" rx="3" fill="#235c69"/>')
        p.append(f'<rect x="442" y="{y}" width="{7.9*b:.1f}" height="22" rx="3" fill="#885024"/>')
        p.append(f'<text x="405" y="{y+17}" text-anchor="middle" font-size="16">{key}</text>')
        p.append(f'<text x="{362-7.9*a:.1f}" y="{y+17}" text-anchor="end" font-size="15">{label(a)}</text><text x="{448+7.9*b:.1f}" y="{y+17}" font-size="15">{label(b)}</text>')
p += ['<text x="32" y="584" font-size="17">Данные: WDI. Общая шкала в процентах. Возрастные группы не равны по ширине.</text>']
save("D-07.svg",p)
p=svg("Из чего складывается возрастная нагрузка","На 100 жителей 15–64 лет · 2023 год",
      "Япония: 19,8 детей и 50,3 пожилых на сто. Нигер: 93,1 и 5,1 на сто.",400)
left,scale=160,5.5
for n in (0,25,50,75,100):
    x=left+n*scale
    p.append(f'<path d="M{x} 117v175" stroke="#adbfba"/><text x="{x}" y="316" text-anchor="middle" font-size="16">{n}</text>')
for i,(country,g) in enumerate(data.items()):
    y=145+76*i
    a,b=(sum(g[k])*100/sum(g["15-64"]) for k in ("0-14","65+"))
    p.append(f'<text x="31" y="{y+30}" font-size="21" font-weight="700">{names[country]}</text>')
    p.append(f'<rect x="{left}" y="{y}" width="{a*scale:.1f}" height="37" fill="#235c69" rx="2"/>')
    p.append(f'<rect x="{left+a*scale:.1f}" y="{y}" width="{b*scale:.1f}" height="37" fill="#885024" rx="2"/>')
    p.append(f'<text x="{left+a*scale/2:.1f}" y="{y+25}" text-anchor="middle" fill="#fff" font-size="17">{label(a)}</text>')
    if b>=10:
        p.append(f'<text x="{left+(a+b/2)*scale:.1f}" y="{y+25}" text-anchor="middle" fill="#fff" font-size="17">{label(b)}</text>')
    else:
        p.append(f'<text x="{left+(a+b/2)*scale:.1f}" y="{y-6}" text-anchor="middle" fill="#5b381d" font-size="17">{label(b)}</text>')
    p.append(f'<text x="{left+(a+b)*scale+12:.1f}" y="{y+25}" font-size="17" font-weight="700">{label(a+b)}</text>')
p += ['<rect x="32" y="337" width="20" height="14" fill="#235c69"/><text x="61" y="350" font-size="17">0–14 лет</text>',
      '<rect x="165" y="337" width="20" height="14" fill="#885024"/><text x="194" y="350" font-size="17">65 лет и старше</text>',
      '<text x="32" y="378" font-size="16">Данные: WDI. Это возрастное отношение, не число людей на 100 работающих.</text>']
save("D-07-fig4-age-ratios.svg",p)

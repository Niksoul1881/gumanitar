from pathlib import Path
import csv
rows=list(csv.DictReader(Path(__file__).with_name("P-06-udhr-vote.csv").open(encoding="utf-8-sig")))
v={r["category"]:int(r["members"]) for r in rows}
assert v=={"yes":48,"no":0,"abstained":8,"not_voting":2}
seq=["yes"]*v["yes"]+["abstained"]*v["abstained"]+["not_voting"]*v["not_voting"]
colors={"yes":"#2d6654","abstained":"#9d573b","not_voting":"#74637e"}
out=['''<svg xmlns="http://www.w3.org/2000/svg" width="650" height="430" viewBox="0 0 650 430" role="img" aria-labelledby="tit desc">
<title id="tit">Голосование по Всеобщей декларации прав человека</title>
<desc id="desc">Генеральная Ассамблея 10 декабря 1948 года: из 58 членов 48 за, никто против, 8 воздержались и 2 не голосовали.</desc>
<rect width="650" height="430" rx="22" fill="#faf7ed"/>
<g font-family="Arial, sans-serif">
<text x="34" y="46" font-size="29" font-weight="700" fill="#231933">Как голосовали по Декларации</text>
<text x="35" y="79" font-size="21" fill="#4a4155">Генеральная Ассамблея ООН · 10 декабря 1948 года</text>
<text x="35" y="128" font-size="20" fill="#4a4155">Каждый круг — один член из общего состава в 58</text>''']
for i,k in enumerate(seq):
 x=45+(i%29)*20
 y=167+(i//29)*32
 out.append(f'<circle cx="{x}" cy="{y}" r="6.8" fill="{colors[k]}"/>')
for x,y,k,label in [(36,265,"yes","За — 48"),(332,265,"abstained","Воздержались — 8"),(36,315,"no","Против — 0"),(332,315,"not_voting","Не голосовали — 2")]:
 fill=colors.get(k,"none")
 out.append(f'<circle cx="{x+8}" cy="{y-7}" r="8" fill="{fill}" stroke="{fill if fill!="none" else "#74637e"}" stroke-width="2"/><text x="{x+28}" y="{y}" fill="#231933" font-size="22">{label}</text>')
out.append('''<line x1="35" x2="614" y1="348" y2="348" stroke="#ad9eac"/>
<text x="35" y="382" font-size="19" fill="#4a4155">48 «за» не означает, что все 58 голосовали «за».</text>
<text x="35" y="407" font-size="18" fill="#4a4155">Источник: Цифровая библиотека ООН, A/RES/217(III)[A]</text>
</g></svg>''')
Path(__file__).with_name("P-06-fig3-udhr-vote.svg").write_text("\n".join(out)+"\n",encoding="utf-8")

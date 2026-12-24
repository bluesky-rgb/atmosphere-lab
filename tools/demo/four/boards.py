import math,sys
U=dict(wood='wood',ink='ink'); 
try:
    import json; U.update(json.load(open('urls.json')))
except Exception: pass
SER="font-family: 'Noto Serif SC', 'Songti SC', serif"; SAN="font-family: 'Noto Sans SC', 'PingFang SC', sans-serif"
def page(fn,title,body,w=1080,h=1440):
    open(f'project/{fn}.dc.html','w').write(f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@500;700;900&family=Noto+Serif+SC:wght@500;600;700&display=swap">
<style>body{{margin:0}}a{{color:#27405C}}a:hover{{color:#1B2C40}}</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
''')
def foot(col,fam,wt,pos='left: 72px; right: 72px; bottom: 60px'):
    return f'<div style="position: absolute; {pos}; display: flex; justify-content: space-between; align-items: flex-end; color: {col}; {fam}"><span style="font-size: 32px; line-height: 1.4; font-weight: {wt}">盐化完之前，哪儿也不去。</span><span style="display: flex; align-items: flex-end; gap: 14px"><span style="font-family: \'Noto Serif SC\', \'Songti SC\', serif; font-size: 72px; line-height: 1; font-weight: 600">解</span><span style="font-size: 24px; line-height: 1.4; font-weight: {wt}; padding-bottom: 4px">泡脚浴盐</span></span></div>'
SK,SK2,NAV='#F8D8BC','#E9B791','#1E3550'
def foot_svg(m=1):   # 一只脚：正着看就是暂停键的一条竖杠
    T=[(33,44,35,42),(-7,30,23,29),(-33,40,20,25),(-53,58,17,21),(-67,82,15,18)]
    toes=''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}"></ellipse>' for x,y,a,b in T); nails=''.join(f'<ellipse cx="{x}" cy="{y-b*.42:.0f}" rx="{a*.52:.0f}" ry="{b*.34:.0f}"></ellipse>' for x,y,a,b in T)
    return f'<g transform="scale({m} 1)"><g fill="{SK}">{toes}<path d="M-82 84 C-84 140 -72 190 -68 250 L-66 400 L62 400 L64 250 C66 190 72 130 69 52 C60 34 -40 44 -82 84 Z"></path></g><g fill="{SK2}">{nails}</g><path d="M-30 128 C-26 168 -22 200 -22 236 M2 118 C4 160 4 196 2 232 M34 124 C32 160 28 190 26 222" stroke="{SK2}" stroke-width="5" stroke-linecap="round" fill="none"></path><path d="M-80 348 L76 348 L80 470 Q0 486 -84 470 Z" fill="{NAV}"></path><path d="M-79 392 Q0 404 77 392" stroke="#4C6A8C" stroke-width="6" fill="none"></path></g>'
cx,cy,R=540,590,410
rip=''.join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#CDE8E6" stroke-width="{w}" opacity="{o}"></circle>' for r,w,o in ((300,5,.55),(326,4,.40),(348,3,.28)))
page('Pause','解 暂停',f'''<div style="position: relative; width: 1080px; height: 1440px; overflow: hidden; background: #F2A66E; color: #1E3550; {SAN}">
<svg viewBox="0 0 1080 1440" width="1080" height="1440" style="position: absolute; left: 0; top: 0" role="img" aria-label="从上往下看，一只圆盆里放着两只脚，正好是一个暂停键">
<defs><clipPath id="w"><circle cx="{cx}" cy="{cy}" r="{R-44}"></circle></clipPath></defs>
<circle cx="{cx+16}" cy="{cy+26}" r="{R+4}" fill="#D9854B"></circle>
<circle cx="{cx}" cy="{cy}" r="{R}" fill="#FFFBF4"></circle><circle cx="{cx}" cy="{cy}" r="{R-7}" fill="none" stroke="#1E3550" stroke-width="12"></circle>
<circle cx="{cx}" cy="{cy}" r="{R-44}" fill="#1F7F86"></circle>
<g clip-path="url(#w)"><circle cx="{cx}" cy="{cy}" r="{R-44}" fill="#17686F"></circle><circle cx="{cx+10}" cy="{cy+18}" r="{R-46}" fill="#1F7F86"></circle>{rip}</g>
<g transform="translate({cx-128} {cy-236})">{foot_svg(1)}</g><g transform="translate({cx+128} {cy-236})">{foot_svg(-1)}</g>
</svg>
<h1 style="position: absolute; left: 66px; top: 1080px; margin: 0; font-size: 136px; line-height: 1.1; font-weight: 900; letter-spacing: -0.02em">暂停 20 分钟</h1>
{foot('#1E3550',SAN,700)}
</div>''')
# 地铁线路
P=[(110,452),(500,452),(610,562),(860,562),(950,652),(950,700),(870,780),(330,780),(190,920),(190,1000),(270,1080),(560,1080)]
def rounded(P,r=23):
    d=f'M{P[0][0]} {P[0][1]}'
    for a,b,c in zip(P,P[1:],P[2:]):
        u=[(a[0]-b[0]),(a[1]-b[1])]; v=[(c[0]-b[0]),(c[1]-b[1])]; lu=math.hypot(*u); lv=math.hypot(*v); d+=f' L{b[0]+u[0]/lu*r:.0f} {b[1]+u[1]/lu*r:.0f} Q{b[0]} {b[1]} {b[0]+v[0]/lv*r:.0f} {b[1]+v[1]/lv*r:.0f}'
    return d+f' L{P[-1][0]} {P[-1][1]}'
ST=[(110,452,'起来了','7:10',1),(330,452,'挤上去','8:05',1),(735,562,'第一个会','9:30',1),(800,780,'第二个会','11:40',1),(590,780,'饭凉了','13:25',1),(380,780,'改一版','16:40',1),(190,940,'再改一版','19:30',0),(390,1080,'末班车','22:10',2)]
g=''; 
for x,y,n,t,up in ST:
    g+=f'<circle cx="{x}" cy="{y}" r="19" fill="#FFFFFF" stroke="#18242C" stroke-width="7"></circle>'
    if up==2: g+=f'<text x="{x}" y="{y+62}" text-anchor="middle" font-size="32" font-weight="700" fill="#18242C">{n}</text><text x="{x}" y="{y+94}" text-anchor="middle" font-size="24" font-weight="500" fill="#4A5963">{t}</text>'
    elif up: g+=f'<text x="{x}" y="{y-68 if x>150 else y-68}" text-anchor="{"start" if x<150 else "middle"}" font-size="32" font-weight="700" fill="#18242C" {"dx=\'-22\'" if x<150 else ""}>{n}</text><text x="{x}" y="{y-36}" text-anchor="{"start" if x<150 else "middle"}" font-size="24" font-weight="500" fill="#4A5963" {"dx=\'-22\'" if x<150 else ""}>{t}</text>'
    else: g+=f'<text x="{x+42}" y="{y-2}" font-size="32" font-weight="700" fill="#18242C">{n}</text><text x="{x+42}" y="{y+30}" font-size="24" font-weight="500" fill="#4A5963">{t}</text>'
gh=''.join(f'<path d="{rounded(q)}" stroke="#D3DCDD" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"></path>' for q in ([(-20,640),(420,640),(700,920),(1100,920)],[(660,340),(660,700),(440,920),(440,1300)],[(1100,430),(860,430),(520,1240),(-20,1240)][:0] or [(1100,460),(1010,460),(700,770),(700,860),(480,1200),(-20,1200)]))
bx,by=780,1080
page('Metro','解 终点站',f'''<div style="position: relative; width: 1080px; height: 1440px; overflow: hidden; background: #EDF1F1; color: #18242C; {SAN}">
<svg viewBox="0 0 1080 1440" width="1080" height="1440" style="position: absolute; left: 0; top: 0; {SAN}" role="img" aria-label="一条红色的地铁线，站名是忙碌的一天，终点站是一只泡脚盆">
{gh}<path d="{rounded(P)} L{bx} {by}" stroke="#D8452A" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"></path>
<circle cx="{bx}" cy="{by}" r="186" fill="#FFFFFF" stroke="#18242C" stroke-width="14"></circle><circle cx="{bx}" cy="{by}" r="154" fill="#D8452A"></circle><circle cx="{bx}" cy="{by}" r="126" fill="none" stroke="#F0917B" stroke-width="5"></circle><circle cx="{bx}" cy="{by}" r="98" fill="none" stroke="#F0917B" stroke-width="4"></circle>
<g transform="translate({bx-46} {by-86}) scale(0.37)">{foot_svg(1)}</g><g transform="translate({bx+46} {by-86}) scale(0.37)">{foot_svg(-1)}</g>
{g}</svg>
<h1 style="position: absolute; left: 66px; top: 78px; margin: 0; font-size: 104px; line-height: 1.18; font-weight: 900; letter-spacing: -0.02em">终点站到了，<br>请脱鞋。</h1>
{foot('#18242C',SAN,700)}
</div>''')
page('Dock','解 靠岸',f'''<div style="position: relative; width: 1080px; height: 1440px; overflow: hidden; background: #1B2A4D; color: #F4E6CD; {SER}">
<img src="{U['wood']}" alt="木刻版画：一双红皮鞋像两条船停在夜里的水面上，鞋带拴在木桩上" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; object-fit: cover">
<h1 style="position: absolute; left: 66px; top: 74px; margin: 0; writing-mode: vertical-rl; font-size: 108px; line-height: 1.2; letter-spacing: 0.08em; font-weight: 700">靠岸了。</h1>
<div style="position: absolute; left: 0; right: 0; bottom: 0; height: 168px; background: #1B2A4D"></div>
{foot('#F4E6CD',SER,600,'left: 66px; right: 66px; bottom: 44px')}
</div>''')
page('Road','解 千里之行',f'''<div style="position: relative; width: 1080px; height: 1440px; overflow: hidden; background: #F0ECE0; color: #1B1E22; {SER}">
<img src="{U['ink']}" alt="水墨：一个人背对群山坐着泡脚，热气升上去变成山里的雾" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1440px; object-fit: cover">
<h1 style="position: absolute; left: 398px; top: 66px; margin: 0; writing-mode: vertical-rl; font-size: 58px; line-height: 1.55; letter-spacing: 0.08em; font-weight: 600">千里之行，<br>今天先到这里。</h1>
{foot('#1B1E22',SER,600)}
</div>''')

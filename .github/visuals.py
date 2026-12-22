from math import pi,cos,sin
from html import escape
from pathlib import Path
from datetime import date,timedelta

def svg(w,h,s):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial, sans-serif">{s}</svg>'
def box(x,y,w,h,c='#202020',r=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def label(x,y,t,n=18,c='#fafafa',b=400,a='start'):
    return f'<text x="{x}" y="{y}" font-size="{n}" fill="{c}" font-weight="{b}" text-anchor="{a}">{escape(str(t))}</text>'
def line(d,c,w=2):
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
def disk(x,y,r,c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def shape(d,c):
    return f'<path d="{d}" fill="{c}"/>'
def at(x,y,s):
    return f'<g transform="translate({x} {y})">{s}</g>'
white='#fafafa'
muted='#bbbbbb'

colors=['#fafafa','#939393','#dedede','#bababa','#686868','#424242']
def icon(name,c):
    if name=='Jupyter Notebook':
        return line('M3 10 Q14 -2 25 10 M3 18 Q14 30 25 18',c,3)+disk(21,2,2,muted)+disk(5,26,2,muted)
    if name in ['HTML','CSS']:
        return shape('M2 1H26L24 24L14 27L4 24Z',c)+label(14,21,'5' if name=='HTML' else '3',19,'#141414',700,'middle')
    if name=='C#':
        return shape('M14 0L27 7V21L14 28L1 21V7Z',c)+label(14,19,'C#',14,'#141414',700,'middle')
    if name=='Dart':
        return shape('M1 10L11 0H17L27 10V26H16Z',c)+shape('M1 10L9 8L26 26H12Z','#666666')
    if name=='Python':
        return shape('M3 19Q-2 7 6 7H15V6H7Q5 0 14 0Q21 0 21 5V10Q21 14 16 14H10Q5 14 5 19Z','#aaaaaa')+shape('M25 9Q30 21 22 21H13V22H21Q23 28 14 28Q7 28 7 23V18Q7 15 12 15H18Q23 15 23 9Z',c)+disk(11,3,1.3,white)+disk(17,25,1.3,'#353535')
    if name=='Other':return ''.join(disk(i,14,2.6,muted) for i in (5,14,23))
    return box(0,0,28,28,c,6)+label(14,19,{'JavaScript':'JS','TypeScript':'TS','C++':'C++','Shell':'$'}.get(name,name[:2]),13,'#141414',700,'middle')
def dashboard(metrics,langs,stamp):
    s=box(0,0,1100,502,'#101010',0)+label(40,61,'GitHub dashboard',37,white,700)+label(1050,59,'✳',38,white,400,'end')
    s+=box(39,90,381,393,'#202020',26)+box(433,90,630,393,'#1c1c1c',26)
    for i,(v,k) in enumerate(zip(metrics,['Public repos','Stars earned','Contributions / yr','Day streak'])):
        y=158+i*90
        s+=label(67,y,v,42 if v<1000 else 30,white,700)+label(169,y-4,k,22,white)
        if i<3:s+=line(f'M65 {y+28}H389','#414141',1.5)
    s+=label(465,138,'TOP LANGUAGES',18,white,700)+label(1030,138,'By code size',17,muted,400,'end')
    total=sum(langs.values())
    parts=sorted(((k,v) for k,v in langs.items() if k!='Other' and v>0),key=lambda z:-z[1])[:5]
    rest=total-sum(v for k,v in parts)
    if rest:parts.append(('Other',rest))
    angle=-pi/2
    for i,(name,v) in enumerate(parts):
        f=v/total
        end=angle+2*pi*f
        gap=min(.018,pi*f/4)
        def pt(q):return f'{592+94*cos(q)} {303+94*sin(q)}'
        col=colors[i]
        s+=line(f'M{pt(angle+gap)} A94 94 0 {int(end-angle-2*gap>pi)} 1 {pt(end-gap)}',col,30).replace('round','butt',1)
        angle=end
        y=180+i*49
        s+=disk(732,y,6,col)+at(747,y-14,icon(name,white))+label(787,y+7,name if len(name)<17 else name[:15]+'…',19,white)+label(1030,y+7,f'{f:.0%}' if f>=.01 else '<1%',20,white,700,'end')
    if total:
        top=parts[0][0].replace('Jupyter Notebook','Jupyter')
        s+=label(592,307,f'{parts[0][1]/total:.0%}',37,white,700,'middle')+label(592,336,top[:12],17,muted,400,'middle')
    else:s+=label(750,300,'No language data yet',22,muted,400,'middle')
    Path('assets/mono/dashboard.svg').write_text(svg(1100,502,s))
def graph(counts,stamp):
    from itertools import accumulate
    end=date.fromisoformat(stamp)
    vals=counts[-28:]
    totals=list(accumulate(vals))
    peak=max(1,totals[-1])
    s=box(0,0,1000,337,'#1c1c1c',20)
    s+=label(32,44,'Contribution trend',26,white,700)+label(32,75,'Cumulative contributions over 28 days',18,muted)
    for x,v,k,c in [(600,totals[-1],'TOTAL',white),(740,sum(n>0 for n in vals),'ACTIVE DAYS','#fafafa'),(887,max(vals),'BEST DAY','#fafafa')]:
        s+=label(x,45,v,30,c,700,'middle')+label(x,70,k,14,muted,600,'middle')
    cap=((peak+2)//3)*3
    for j in range(4):
        y=267-j*50
        s+=line(f'M80 {y}H952','#414141',1)+label(60,y+6,cap*j//3,16,muted,400,'end')
    pts=[(80+872*i/max(1,len(vals)-1),267-150*t/cap) for i,t in enumerate(totals)]
    path='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    s+='<defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fafafa" stop-opacity=".45"/><stop offset="1" stop-color="#fafafa" stop-opacity=".015"/></linearGradient></defs>'
    s+=shape(path+' L952 267H80Z','url(#area)')+line(path,white,3.5)
    for i,(x,y) in enumerate(pts):
        if vals[i] or i==len(pts)-1:s+=disk(x,y,6,'#1c1c1c')+disk(x,y,4,white)
        if i in {0,7,14,21,len(vals)-1}:
            s+=label(x,307,(end-timedelta(days=len(vals)-1-i)).strftime('%b %d'),17,muted,400,'middle')
    Path('assets/mono/trend.svg').write_text(svg(1000,337,s))

def calendar(days):
    last=date.fromisoformat(days[-1]['date'])
    start=last-timedelta(days=(last.weekday()+1)%7+7*51)
    data={date.fromisoformat(d['date']):d['contributionCount'] for d in days}
    palette=['#353535','#656565','#898989','#bcbcbc','#fafafa']
    s=box(0,0,1000,290,'#1c1c1c',20)+label(30,42,'Contribution calendar',25,white,700)+label(968,42,'52 weeks   /   '+last.strftime('%d %b %Y'),17,muted,400,'end')
    centers=[]
    for row in range(7):
        y=99+row*18
        if row in (1,3,5):s+=label(22,y+12,['Mon','Wed','Fri'][row//2],15,muted)
        for col in (range(52) if row%2==0 else reversed(range(52))):
            x=73+col*17.35
            dt=start+timedelta(days=col*7+row)
            if dt>last:continue
            n=data.get(dt,0)
            color=palette[sum(n>=k for k in (1,3,6,10))]
            s+=box(x,y,14.2,14.2,color,3)
            if row==0 and dt.day<=7 and col<51:s+=label(x,84,dt.strftime('%b'),15,muted)
            centers.append((x+7.1,y+7.1))
    s+=label(30,261,'Active days',17,muted)+label(135,261,sum(v>0 and dt>=start for dt,v in data.items()),18,white,700)
    s+=label(724,261,'Less',16,muted)+label(922,261,'More',16,muted)
    for j,c in enumerate(palette):s+=box(776+26*j,248,15,15,c,3)
    path='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in centers+centers[-2::-1])
    s+=f'<defs><path id="route" d="{path}"/></defs>'
    s+='<style>@media (prefers-reduced-motion:reduce){#snake{display:none}}</style><g id="snake">'
    for j in reversed(range(10)):
        s+=f'<g opacity="{1-j*.08}"><animateMotion dur="58s" begin="-{8-j*.08:.2f}s" repeatCount="indefinite" rotate="auto"><mpath xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="#route"/></animateMotion>'
        s+=box(-7,-7,14,14,'#fafafa' if j==0 else '#dedede',4)
        if not j:s+=disk(3,-3,1.5,'#202020')+disk(3,3,1.5,'#202020')
        s+='</g>'
    Path('assets/mono/heatmap.svg').write_text(svg(1000,290,s+'</g>'))

def recent_cards(rows):
    links=[]
    for i,r in enumerate(rows[:3]):
        color=[white,'#fafafa','#fafafa'][i]
        name=r['name']
        lang=(r.get('primaryLanguage') or {}).get('name','Code')
        when=(r.get('pushedAt') or '')[:10]
        s=box(0,0,326,138,'#202020',15)
        s+=at(19,16,line('M4 24V4H23V20H7Q4 20 4 24Q4 27 7 27H23 M9 9H16',color,2))
        s+=label(62,37,'0'+str(i+1)+'   /   '+when,15,muted,600)+at(278,17,line('M6 22L22 6M8 6H22V20',color))
        s+=label(21,81,name if len(name)<=22 else name[:20]+'…',21 if len(name)<=19 else 17,white,700)
        s+=disk(27,111,5,color)+label(42,117,lang[:22],17,muted)
        f='assets/mono/push-'+str(i+1)+'.svg'
        Path(f).write_text(svg(326,138,s))
        links.append(f'<a href="{escape(r["url"])}"><img src="{f}" width="32%" alt="{escape(name)} · {escape(lang)} · {when}" /></a>')
    return ' '.join(links) or '[Browse repositories](https://github.com/israr499?tab=repositories)'

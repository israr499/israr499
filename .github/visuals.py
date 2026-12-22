from math import pi,cos,sin
from html import escape
from pathlib import Path
from datetime import date,timedelta

def svg(w,h,s):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial, sans-serif">{s}</svg>'
def box(x,y,w,h,c='#141b26',r=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def label(x,y,t,n=18,c='#f0f6fc',b=400,a='start'):
    return f'<text x="{x}" y="{y}" font-size="{n}" fill="{c}" font-weight="{b}" text-anchor="{a}">{escape(str(t))}</text>'
def line(d,c,w=2):
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
def disk(x,y,r,c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def shape(d,c):
    return f'<path d="{d}" fill="{c}"/>'
def at(x,y,s):
    return f'<g transform="translate({x} {y})">{s}</g>'
white='#f0f6fc'
muted='#a8b5c7'
mint='#5eead4'
colors=['#ff994b','#ff705c','#ba93ff','#50c9ff','#ffe17a','#65738a']
def icon(name,c):
    if name=='Jupyter Notebook':
        return line('M3 10 Q14 -2 25 10 M3 18 Q14 30 25 18',c,3)+disk(21,2,2,muted)+disk(5,26,2,muted)
    if name in ['HTML','CSS']:
        return shape('M2 1H26L24 24L14 27L4 24Z',c)+label(14,21,'5' if name=='HTML' else '3',19,'#101722',700,'middle')
    if name=='C#':
        return shape('M14 0L27 7V21L14 28L1 21V7Z',c)+label(14,19,'C#',14,'#111725',700,'middle')
    if name=='Dart':
        return shape('M1 10L11 0H17L27 10V26H16Z',c)+shape('M1 10L9 8L26 26H12Z','#158bd0')
    if name=='Python':
        return shape('M3 19Q-2 7 6 7H15V6H7Q5 0 14 0Q21 0 21 5V10Q21 14 16 14H10Q5 14 5 19Z','#509de4')+shape('M25 9Q30 21 22 21H13V22H21Q23 28 14 28Q7 28 7 23V18Q7 15 12 15H18Q23 15 23 9Z',c)+disk(11,3,1.3,white)+disk(17,25,1.3,'#353535')
    if name=='Other':return ''.join(disk(i,14,2.6,muted) for i in (5,14,23))
    return box(0,0,28,28,c,6)+label(14,19,{'JavaScript':'JS','TypeScript':'TS','C++':'C++','Shell':'$'}.get(name,name[:2]),13,'#111725',700,'middle')
def dashboard(metrics,langs,stamp):
    s=box(0,0,1000,553,'#0d131d',20)
    paths=['M4 24V4H23V20H7Q4 20 4 24Q4 27 7 27H23 M9 9H16','M14 2L18 10L27 11L20 18L22 27L14 23L6 27L8 18L1 11L10 10Z','M1 15H7L11 4L17 25L21 15H27','M14 2Q27 12 24 20Q21 29 11 26Q1 23 6 11L10 15Q15 10 14 2Z']
    for i,(name,num) in enumerate(zip(['Public repos','Stars earned','Contributions · 1y','Day streak'],metrics)):
        x=18+243*i
        s+=box(x,18,234,114)+at(x+18,39,line(paths[i],['#72adff','#ffce6a',mint,'#ff8e62'][i],2.4))+label(x+62,70,num,39,white,700)+label(x+20,108,name,19,muted)
    s+=label(34,186,'Top languages',28,white,700)+label(966,184,'Code by size   /   '+stamp,17,muted,400,'end')
    total=sum(langs.values())
    parts=sorted(((k,v) for k,v in langs.items() if k!='Other'),key=lambda p:-p[1])[:5]
    if total>sum(v for _,v in parts):parts.append(('Other',total-sum(v for _,v in parts)))
    arc=-pi/2
    for i,(name,v) in enumerate(parts):
        if v<=0:continue
        f=v/total
        c=colors[i]
        end=arc+2*pi*f
        gap=min(.014,pi*f/4)
        def pt(t):return f'{200+123*cos(t):.2f} {361+123*sin(t):.2f}'
        s+=line(f'M{pt(arc+gap)} A123 123 0 {int(end-arc-2*gap>pi)} 1 {pt(end-gap)}',c,30).replace('round','butt',1)
        arc=end
        y=224+i*51
        s+=at(395,y,icon(name,c))+label(437,y+21,name if len(name)<18 else name[:16]+'…',19,white,600)+box(630,y+10,252,9,'#263244',4)+box(630,y+10,max(2,f*252),9,c,4)+label(964,y+21,f'{f:.0%}' if f>=.01 else '<1%',20,c,700,'end')
    if total:
        s+=label(200,361,f'{parts[0][1]/total:.0%}',49,white,700,'middle')+label(200,395,parts[0][0][:17],18,muted,400,'middle')
    else:s+=label(500,350,'No language data yet',22,muted,400,'middle')
    Path('assets/dashboard.svg').write_text(svg(1000,553,s))
def graph(counts,stamp):
    from itertools import accumulate
    end=date.fromisoformat(stamp)
    vals=counts[-28:]
    totals=list(accumulate(vals))
    peak=max(1,totals[-1])
    s=box(0,0,1000,337,'#0d131d',20)
    s+=label(32,44,'Contribution trend',26,white,700)+label(32,75,'Cumulative contributions over 28 days',18,muted)
    for x,v,k,c in [(600,totals[-1],'TOTAL',mint),(740,sum(n>0 for n in vals),'ACTIVE DAYS','#88baff'),(887,max(vals),'BEST DAY','#c0a5ff')]:
        s+=label(x,45,v,30,c,700,'middle')+label(x,70,k,14,muted,600,'middle')
    cap=((peak+2)//3)*3
    for j in range(4):
        y=267-j*50
        s+=line(f'M80 {y}H952','#243143',1)+label(60,y+6,cap*j//3,16,muted,400,'end')
    pts=[(80+872*i/max(1,len(vals)-1),267-150*t/cap) for i,t in enumerate(totals)]
    path='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    s+='<defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#2dd4bf" stop-opacity=".45"/><stop offset="1" stop-color="#2dd4bf" stop-opacity=".015"/></linearGradient></defs>'
    s+=shape(path+' L952 267H80Z','url(#area)')+line(path,mint,3.5)
    for i,(x,y) in enumerate(pts):
        if vals[i] or i==len(pts)-1:s+=disk(x,y,6,'#0d131d')+disk(x,y,4,mint)
        if i in {0,7,14,21,len(vals)-1}:
            s+=label(x,307,(end-timedelta(days=len(vals)-1-i)).strftime('%b %d'),17,muted,400,'middle')
    Path('assets/trend.svg').write_text(svg(1000,337,s))

def calendar(days):
    last=date.fromisoformat(days[-1]['date'])
    start=last-timedelta(days=(last.weekday()+1)%7+7*51)
    data={date.fromisoformat(d['date']):d['contributionCount'] for d in days}
    palette=['#202e40','#164f56','#19877f','#33c8ac','#91ffe3']
    s=box(0,0,1000,290,'#0d131d',20)+label(30,42,'Contribution calendar',25,white,700)+label(968,42,'52 weeks   /   '+last.strftime('%d %b %Y'),17,muted,400,'end')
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
        s+=box(-7,-7,14,14,'#d6fbff' if j==0 else '#8a94ff',4)
        if not j:s+=disk(3,-3,1.5,'#141b26')+disk(3,3,1.5,'#141b26')
        s+='</g>'
    Path('assets/heatmap.svg').write_text(svg(1000,290,s+'</g>'))

def recent_cards(rows):
    links=[]
    for i,r in enumerate(rows[:3]):
        color=[mint,'#9bbfff','#cfabff'][i]
        name=r['name']
        lang=(r.get('primaryLanguage') or {}).get('name','Code')
        when=r.get('pushedAt','')[:10]
        s=box(0,0,326,138,'#121c2a',15)
        s+=at(19,16,line('M4 24V4H23V20H7Q4 20 4 24Q4 27 7 27H23 M9 9H16',color,2))
        s+=label(62,37,'0'+str(i+1)+'   /   '+when,15,muted,600)+at(278,17,line('M6 22L22 6M8 6H22V20',color))
        s+=label(21,81,name if len(name)<=22 else name[:20]+'…',21 if len(name)<=19 else 17,white,700)
        s+=disk(27,111,5,color)+label(42,117,lang[:22],17,muted)
        f='assets/push-'+str(i+1)+'.svg'
        Path(f).write_text(svg(326,138,s))
        links.append(f'<a href="{escape(r["url"])}"><img width="32%" src="{f}" alt="{escape(name)} · {escape(lang)} · {when}" /></a>')
    return ' '.join(links) or '[Browse repositories](https://github.com/israr499?tab=repositories)'

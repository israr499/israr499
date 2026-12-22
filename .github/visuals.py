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
    window=counts[-84:]
    weeks=[sum(window[i:i+7]) for i in range(0,len(window),7)]
    peak=max(weeks+[1])
    s=box(0,0,1000,310,'#0d131d',20)+label(32,48,'Weekly contributions',26,white,700)+label(966,46,f'{sum(window)} total   /   Last 12 weeks',19,mint,600,'end')
    for y in (99,167,235):s+=line(f'M32 {y}H968','#263244',1)
    points=[]
    for i,v in enumerate(weeks):
        x=57+80*i
        y=234-130*v/peak
        points.append((x,y))
        d=date.fromisoformat(stamp)-timedelta(days=7*(len(weeks)-1-i))
        s+=label(x,274,d.strftime('%b %d'),15,muted,400,'middle')
    path='M'+' L'.join(f'{x} {y}' for x,y in points)
    s+='<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#54dbcd" stop-opacity=".36"/><stop offset="1" stop-color="#54dbcd" stop-opacity=".02"/></linearGradient></defs>'+shape(path+f' L{points[-1][0]} 235H57Z','url(#g)')+line(path,mint,3)
    for x,y in points:
        s+=disk(x,y,5,mint)+label(x,y-16,int(round((234-y)*peak/130)),16,white,700,'middle')
    Path('assets/activity.svg').write_text(svg(1000,310,s))

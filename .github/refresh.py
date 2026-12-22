from collections import Counter
from pathlib import Path
import json, subprocess

query = """query {
 user(login:"israr499") {
  repositories(first:100, privacy:PUBLIC, ownerAffiliations:[OWNER], isFork:false, orderBy:{field:PUSHED_AT,direction:DESC}){
   totalCount nodes {name url stargazerCount isArchived languages(first:20,orderBy:{field:SIZE,direction:DESC}) { edges {size node{name}} }}
  }
  contributionsCollection { contributionCalendar {weeks {contributionDays {date contributionCount}}}}
 }
}"""

def update(u):
    repos=u['repositories']
    rows=repos['nodes']
    languages=Counter()
    for r in rows:
        for edge in r['languages']['edges']:
            languages[edge['node']['name']]+=edge['size']
    days=[d for w in u['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']]
    counts=[d['contributionCount'] for d in days]
    streak=0
    for n in reversed(counts if counts[-1] else counts[:-1]):
        if not n: break
        streak+=1
    last=counts[-84:]
    peak=max(1,max(last))
    bars=''.join(f'<rect x="{20+i*12}" y="{135-93*n/peak:.2f}" width="8" height="{1+93*n/peak:.2f}" rx="2" fill="{"#eeeeee" if n else "#666666"}"/>' for i,n in enumerate(last))
    Path('assets/activity.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1048 156"><rect width="1048" height="156" rx="12" fill="#101010"/><text x="20" y="28" fill="#ddd" font-family="monospace" font-size="18">DAILY CONTRIBUTIONS   /   12 WEEKS   /   THROUGH {days[-1]["date"]}</text>{bars}</svg>')
    totals=sum(languages.values())
    langs=' · '.join(f'{name} {size/totals:.0%}' for name,size in languages.most_common(5) if size)
    recent=[f'[{r["name"]}]({r["url"]})' for r in rows if not r['isArchived'] and r['name'].lower()!='israr499'][:3]
    block=f"""**{repos['totalCount']}** public original repositories · **{sum(r['stargazerCount'] for r in rows)}** stars · **{sum(counts)}** contributions in the past year · **{streak}** consecutive active days

![Daily contribution counts for the last 12 weeks](assets/activity.svg)

**Top languages by code size**  
{langs or 'No language data yet'}

**Recently pushed**  
{' · '.join(recent)}"""
    if Path('assets/snake.svg').exists():
        block+='\n\n![Animated contribution snake](assets/snake.svg)'
    page=Path('README.md')
    text=page.read_text()
    resume='[![Download résumé](https://img.shields.io/badge/Download_R%C3%A9sum%C3%A9-222222?style=flat-square)](https://github.com/israr499/israr499/raw/HEAD/resume.pdf)' if Path('resume.pdf').is_file() else ''
    for key,value in [('activity',block),('resume',resume)]:
        start,end=f'<!-- {key} -->',f'<!-- /{key} -->'
        assert text.count(start)==text.count(end)==1
        text=text.split(start)[0]+start+'\n'+value+'\n'+end+text.split(end)[1]
    page.write_text(text)

if __name__=='__main__':
    result=subprocess.check_output(['gh','api','graphql','-f','query='+query])
    update(json.loads(result)['data']['user'])

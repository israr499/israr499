from visuals import dashboard, graph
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
    stamp=days[-1]['date']
    dashboard([repos['totalCount'],sum(r['stargazerCount'] for r in rows),sum(counts),streak],languages,stamp)
    graph(counts,stamp)
    recent=[f'[{r["name"]}]({r["url"]})' for r in rows if not r['isArchived'] and r['name'].lower()!='israr499'][:3]
    block=f"""![Public repositories, stars, contributions, streak and language breakdown](assets/dashboard.svg)

![Weekly GitHub contributions over 12 weeks](assets/activity.svg)

**Recently pushed**  
{' · '.join(recent)}"""
    if Path('assets/snake.svg').exists():
        block+='\n\n![Animated contribution snake](assets/snake.svg)'
    page=Path('README.md')
    text=page.read_text()
    resume='[![Download résumé](assets/resume.svg)](https://github.com/israr499/israr499/raw/HEAD/resume.pdf)' if Path('resume.pdf').is_file() else ''
    for key,value in [('activity',block),('resume',resume)]:
        start,end=f'<!-- {key} -->',f'<!-- /{key} -->'
        assert text.count(start)==text.count(end)==1
        text=text.split(start)[0]+start+'\n'+value+'\n'+end+text.split(end)[1]
    page.write_text(text)

if __name__=='__main__':
    result=subprocess.check_output(['gh','api','graphql','-f','query='+query])
    update(json.loads(result)['data']['user'])

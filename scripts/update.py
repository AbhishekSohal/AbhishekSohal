import os, json, urllib.request, datetime, math
from pathlib import Path
from xml.sax.saxutils import escape
A=Path(__file__).resolve().parents[1]/'assets'
C='#38e9df'; P='#ff347f'; T='#bccbd7'
def text(x,y,s,size=16,c=T):
    return f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" fill="{c}">{escape(str(s))}</text>'
def save(name,h,body):
    (A/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}"><rect x="1" y="1" width="898" height="{h-2}" rx="12" fill="#080b12" stroke="#28515b"/>{body}</svg>',encoding='utf-8')
    print('Generated',name,flush=True)
def request(url,q,token=None):
    headers={'User-Agent':'AS-profile','Accept':'application/json','Content-Type':'application/json'}
    if token: headers['Authorization']='Bearer '+token
    with urllib.request.urlopen(urllib.request.Request(url,data=json.dumps({'query':q}).encode(),headers=headers),timeout=30) as f: result=json.load(f)
    if result.get('errors'): raise RuntimeError(str(result['errors']))
    return result['data']
def render(gh,lc,weeks,stamp):
    body=text(25,32,'SYSTEM TELEMETRY // '+stamp,17,C)
    for x in (20,460):body+=f'<rect x="{x}" y="50" width="420" height="245" rx="9" fill="#0d1620" stroke="#28515b"/>'
    body+=text(40,80,'GITHUB // API VISIBLE',17,C)+text(40,135,gh[2],48,C)+text(40,158,'CONTRIBUTIONS',14)
    totals=[sum(d['contributionCount'] for d in w['contributionDays']) for w in weeks][-24:]; peak=max(totals+[1])
    for i,n in enumerate(totals):
        h=35*n/peak; body+=f'<rect x="{40+i*15}" y="{207-h}" width="9" height="{max(h,1)}" fill="{C}" opacity=".65"/>'
    body+=text(40,245,gh[0],25,C)+text(40,270,'PUBLIC REPOS',13)+text(245,245,gh[1],25,C)+text(245,270,'FOLLOWERS',13)
    body+=text(480,80,'LEETCODE // SOLVED',17,C)
    total=lc.get('All',0); circ=2*math.pi*61; offset=0
    body+='<circle cx="555" cy="180" r="61" fill="none" stroke="#24343d" stroke-width="9"/>'
    for i,(k,col) in enumerate(zip(['Easy','Medium','Hard'],[C,'#e9b949',P])):
        n=lc.get(k,0); length=circ*n/total if total else 0
        if length:body+=f'<circle cx="555" cy="180" r="61" fill="none" stroke="{col}" stroke-width="9" stroke-dasharray="{length} {circ}" stroke-dashoffset="{-offset}" transform="rotate(-90 555 180)"/>'
        offset+=length; body+=text(645,135+i*48,k.upper(),15,col)+text(795,135+i*48,lc.get(k,'N/A'),20,col)
    body+=f'<g text-anchor="middle">{text(555,183,lc.get("All","N/A"),31,C)}{text(555,204,"SOLVED",12)}</g>'
    save('telemetry.svg',325,body+text(25,315,'GitHub totals reflect token visibility. N/A = unavailable.',12))
    body=text(25,30,'CONTRIBUTION MATRIX // API VISIBLE',18,C); last=''
    for i,w in enumerate(weeks):
        for j,d in enumerate(w['contributionDays']):
            n=d['contributionCount']; x=45+i*14+j*5; y=120+j*12; h=min(55,n*4); y-=h; col=C if n else '#24343d'
            body+=f'<path d="M{x} {y}l9 -4 8 4 -9 4Z" fill="{col}"/><path d="M{x} {y}l8 4v{h}l-8 -4Z" fill="#1c6570"/><path d="M{x+8} {y+4}l9 -4v{h}l-9 4Z" fill="#12404c"/>'
        if w['contributionDays']:
            date=w['contributionDays'][0].get('date',''); month=date[:7]
            if month!=last and date:
                body+=text(45+i*14,52,datetime.date.fromisoformat(date).strftime('%b'),11); last=month
    save('contributions.svg',235,body+text(25,220,f'{gh[2]} contributions | {stamp}',14))
def main():
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'); gh=['N/A']*3; lc={}; weeks=[]
    try:
        u=request('https://api.github.com/graphql','{ user(login:"AbhishekSohal") { repositories(privacy:PUBLIC,ownerAffiliations:OWNER) { totalCount } followers { totalCount } contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }',os.environ['GH_TOKEN'])['user']; cal=u['contributionsCollection']['contributionCalendar']; weeks=cal['weeks']; gh=[u['repositories']['totalCount'],u['followers']['totalCount'],cal['totalContributions']]; print('GitHub:',gh)
    except Exception as e: print('::warning::GitHub sync failed:',e)
    try:
        rows=request('https://leetcode.com/graphql','{ matchedUser(username:"Abhishek_Sohal") { submitStatsGlobal { acSubmissionNum { difficulty count } } } }')['matchedUser']['submitStatsGlobal']['acSubmissionNum']; lc={r['difficulty']:r['count'] for r in rows}; print('LeetCode:',lc)
    except Exception as e: print('::warning::LeetCode sync failed:',e)
    if not weeks and not lc: raise RuntimeError('Both data sources failed; preserving existing assets')
    render(gh,lc,weeks,stamp)
if __name__=='__main__': main()

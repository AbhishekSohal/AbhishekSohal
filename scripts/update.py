import os,json,urllib.request,datetime,re
from pathlib import Path
from xml.sax.saxutils import escape
print("Starting cyber profile update...", flush=True)
print("Script location:", __file__, flush=True)
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'assets'; USER='AbhishekSohal'
def request(url,query=None,token=None):
 headers={'User-Agent':'AS-profile','Accept':'application/json'}
 if token: headers['Authorization']='Bearer '+token
 if query: headers['Content-Type']='application/json'
 with urllib.request.urlopen(urllib.request.Request(url,data=json.dumps({'query':query}).encode() if query else None,headers=headers),timeout=30) as f:return json.load(f)
def text(x,y,s,size=17,color='#bccbd7'):return f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" fill="{color}">{escape(str(s))}</text>'
def save(name,h,body): (A/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}"><rect width="900" height="{h}" rx="12" fill="#080b12"/>{body}</svg>')
cyan='#38e9df'; stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d UTC'); token=os.environ['GH_TOKEN']
q='{ user(login:"AbhishekSohal") { repositories(privacy:PUBLIC,ownerAffiliations:OWNER) { totalCount } followers { totalCount } contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { contributionCount } } } } } }'
try:
 u=request('https://api.github.com/graphql',q,token)['data']['user']; cal=u['contributionsCollection']['contributionCalendar']; weeks=cal['weeks']; body=text(25,30,'CONTRIBUTION MATRIX // LAST YEAR',18,cyan)
 for i,w in enumerate(weeks):
  for j,d in enumerate(w['contributionDays']):
   n=d['contributionCount']; x=65+i*14+j*5; y=105+j*12; h=min(42,n*4); c='#38e9df' if n else '#24343d'; y-=h
   body+=f'<path d="M{x} {y}l10 -4 9 4 -10 4Z" fill="{c}"/><path d="M{x} {y}l9 4v{h}l-9 -4Z" fill="#1c6570"/><path d="M{x+9} {y+4}l10 -4v{h}l-10 4Z" fill="#12404c"/>'
 save('contributions.svg',220,body+text(25,205,f"{cal['totalContributions']} contributions | {stamp}",14))
 gh=[u['repositories']['totalCount'],u['followers']['totalCount'],cal['totalContributions']]
except Exception as e: print('GitHub sync failed:',e); gh=['N/A']*3
try:
 q='{ matchedUser(username:"Abhishek_Sohal") { submitStatsGlobal { acSubmissionNum { difficulty count } } } }'; rows=request('https://leetcode.com/graphql',q)['data']['matchedUser']['submitStatsGlobal']['acSubmissionNum']; lc={r['difficulty']:r['count'] for r in rows}
except Exception as e: print('LeetCode sync failed:',e); lc={}
body=text(25,32,'SYSTEM TELEMETRY // '+stamp,17,cyan)
for i,(k,v) in enumerate(zip(['PUBLIC REPOS','FOLLOWERS','CONTRIBUTIONS','LEETCODE SOLVED','EASY','MEDIUM','HARD'],gh+[lc.get(k,'N/A') for k in ['All','Easy','Medium','Hard']])):
 x=25+(i%4)*220;y=75+(i//4)*85;body+=text(x,y,k,13)+text(x,y+32,v,27,cyan)
save('telemetry.svg',235,body+text(25,218,'N/A = source unavailable at last sync',12))
try:
 events=request(f'https://api.github.com/users/{USER}/events/public',token=token); lines=[]
 for e in events:
  name=e['repo']['name']; typ=e['type']; date=e['created_at'][:10]; lines.append(f'- `{date}` {typ} — [{name}](https://github.com/{name})')
  if len(lines)==5:break
 f=ROOT/'README.md'; s=f.read_text(); f.write_text(re.sub(r'(?<=<!-- ACTIVITY:START -->).*?(?=<!-- ACTIVITY:END -->)','\n'+('\n'.join(lines) or 'No recent public events.')+'\n',s,flags=re.S))
except Exception as e:print('Activity sync failed:',e)
 print("Update execution completed.", flush=True)

for filename in ["telemetry.svg", "contributions.svg"]:
    path = A / filename

    if path.exists():
        print(
            f"{filename}: {path.stat().st_size} bytes",
            flush=True
        )
    else:
        raise FileNotFoundError(path)

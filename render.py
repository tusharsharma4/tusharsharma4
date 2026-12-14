"""Run with Python 3.10+ from anywhere. Pass --live with GH_TOKEN to refresh."""
from pathlib import Path
import base64, random, math, sys, json, os, urllib.request, datetime as dt
from html import escape
out=Path(__file__).resolve().parent
user='tusharsharma4'
repos=['Voluma','Personal-Portfolio','Robbo-Soccer',user]
descs=['A 3D library for exploring books.','My projects, skills and engineering work.','A robotics project for the soccer field.','The solar system on my GitHub profile.']
names=['TypeScript','HTML','JavaScript','CSS']
colors=['#3178c6','#ec5026','#f5df53','#b297ce']
counts=[4,6,5]
stars=[3,2,0,0]
forks=[0]*4
langs=names[:2]+['','']
percent=[62,16,12,9]
metrics=[15,15,122]
grid=['00000000000000100000000043','00000000000000001000001034','00000000000000001000001041','00000000000002110003000022','00000000000001000001000042','00000000000001000000000042','00000000000001000001002422']
if '--live' in sys.argv:
    today=dt.datetime.now(dt.timezone.utc).date()
    def fetch(start,end,extra=''):
        q='''query {user(login:"%s"){%s contributionsCollection(from:"%sT00:00:00Z", to:"%sT23:59:59Z"){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'''%(user,extra,start,end)
        req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=q)).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
        result=json.load(urllib.request.urlopen(req,timeout=40))
        if result.get('errors'): raise ValueError(result['errors'])
        data=result['data']['user']
        days={dt.date.fromisoformat(d['date']):d['contributionCount'] for w in data['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']}
        return data,days
    data,days=fetch(today-dt.timedelta(days=364),today,'''followers{totalCount} repositories(first:100,ownerAffiliations:[OWNER],privacy:PUBLIC){totalCount nodes{name stargazerCount forkCount primaryLanguage{name} languages(first:50,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}''')
    if today.timetuple().tm_yday==366:
        days.update(fetch(today.replace(month=1,day=1),today.replace(month=1,day=1))[1])
    rs=data['repositories']
    if rs['totalCount']>100: raise ValueError('Add repository pagination before refreshing')
    lookup={r['name'].lower():r for r in rs['nodes']}
    counts=[data['followers']['totalCount'],rs['totalCount'],sum(r['stargazerCount'] for r in rs['nodes'])]
    for i,n in enumerate(repos):
        r=lookup[n.lower()]
        stars[i],forks[i],langs[i]=r['stargazerCount'],r['forkCount'],(r['primaryLanguage'] or {}).get('name','')
    edges=[e for r in rs['nodes'] for e in r['languages']['edges']]
    percent=[round(100*sum(e['size'] for e in edges if e['node']['name']==n)/max(1,sum(e['size'] for e in edges))) for n in names]
    first=today-dt.timedelta(days=175+(today.weekday()+1)%7)
    grid=[[sum(days.get(first+dt.timedelta(days=x*7+y),0)>=k for k in [1,3,6,10]) for x in range(26)] for y in range(7)]
    run=best=0
    for date in sorted(days):
        if date>today or (date==today and not days[date]):continue
        run=run+1 if days[date] else 0
        best=max(best,run)
    metrics=[run,best,sum(v for d,v in days.items() if d.year==today.year and d<=today)]
avatar=base64.b64encode((out/'avatar.jpg').read_bytes()).decode()
gold='#ffda80'
white='#f0f3ff'
gray='#b4bdd2'
def text(x,y,s,size=14,c=white,b=500,a='start',mono=True,spacing=0):
    font='Consolas, monospace' if mono else 'Arial, sans-serif'
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{b}" fill="{c}" text-anchor="{a}" letter-spacing="{spacing}">{escape(str(s))}</text>'
def dot(x,y,r,c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def panel(file,w,h,title,body):
    rng=random.Random(file)
    sky=''
    for j in range(int(w*h/2800)):
        x,y=rng.randrange(6,w-6),rng.randrange(6,h-6)
        sky+=f'<g opacity="{rng.uniform(.23,.82):.2f}">'+dot(x,y,rng.choice([.55,.75,1,1.15]),'#dae5ff')
        if file=='solar' and j%6==0:sky+=f'<animate attributeName="opacity" values=".18;.98;.18" dur="{3+j%7}s" repeatCount="indefinite"/>'
        sky+='</g>'
    bg='#060712' if file=='solar' else 'url(#night)'
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<title>{escape(title)}</title>
<defs>
<linearGradient id="night" x2="1" y2="1"><stop stop-color="#0d1329"/><stop offset="1" stop-color="#050710"/></linearGradient>
<radialGradient id="sun"><stop stop-color="#ffc858" stop-opacity=".74"/><stop offset=".48" stop-color="#ffd35a" stop-opacity=".24"/><stop offset="1" stop-color="#ffbf39" stop-opacity="0"/></radialGradient>
<radialGradient id="shine" cx=".34" cy=".28" r=".75"><stop stop-color="#fff" stop-opacity=".33"/><stop offset=".65" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".2"/></radialGradient>
<linearGradient id="tail"><stop stop-color="#b4ceff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
</defs>
<rect width="{w}" height="{h}" rx="17" fill="{bg}"/>{sky}
{body}</svg>'''
    (out/(file+'.svg')).write_text(svg,encoding='utf8')
def portrait(x,y,r):
    return f'<clipPath id="mask">{dot(x,y,r,white)}</clipPath>'+dot(x,y,r+4,gold)+f'<image x="{x-r}" y="{y-r}" width="{2*r}" height="{2*r}" clip-path="url(#mask)" xlink:href="data:image/jpeg;base64,{avatar}"/>'
def logo(i,x,y,s):
    bg,fg=(white,colors[i]) if i!=2 else ('#242432',colors[i])
    if i in [1,3]:
        shape=f'<path d="M-13 -14H13L11 11 0 15 -11 11Z" fill="{bg}"/><path d="M-8 -8H8L7 -4H-4L-4 -1H7L6 7 0 9 -6 7 -7 3H-3L0 5 3 4 3 2H-7Z" fill="{fg}"/>'
        if i==3:shape=shape.replace('H8L7 -4H-4L-4 -1H7','H8L7 -1H7').replace('2H-7Z','2H-2V-2H4V-4H-8Z')
    else:shape=f'<rect x="-14" y="-14" width="28" height="28" rx="2" fill="{bg}"/>'+text(1,10,['TS','','JS',''][i],18,fg,800,'middle',False)
    return f'<g transform="translate({x} {y}) scale({s})">{shape}</g>'
def orbit(rx,ry,phase,duration):
    pts=[]
    x,y=rx*math.cos(math.radians(phase)),ry*math.sin(math.radians(phase))
    for k in range(121):
        angle=math.radians(phase+3*k)
        pts.append(f'{rx*math.cos(angle)-x:.2f},{ry*math.sin(angle)-y:.2f}')
    return f'<g transform="translate({x:.2f} {y:.2f})"><animateMotion dur="{duration}s" repeatCount="indefinite" calcMode="linear" path="M{" L".join(pts)}"/>'
s=text(26,38,'SOLAR SYSTEM · @TUSHARSHARMA4',14,white,700,spacing=1)
s+=text(26,548,'TUSHAR SHARMA',12,gray,700)+text(934,548,'planets = languages · moons = repos · comets = projects',13,gray,500,'end')
s+='<g transform="translate(480 286)">'
for rx in [201,249,299,346]:
    s+=f'<ellipse rx="{rx}" ry="{rx*.52}" stroke="#596385" stroke-dasharray="3 7" stroke-opacity=".38" fill="none"/>'
s+='<g><animate attributeName="opacity" values=".7;1;.7" dur="5s" repeatCount="indefinite"/>'+dot(0,0,121,'url(#sun)')+'</g>'+portrait(0,0,39)
for i,(rx,phase,r) in enumerate(zip([201,249,299,346],[-16,74,164,254],[29,22,21,20])):
    s+=orbit(rx,rx*.52,phase,34)+dot(0,0,r,colors[i])+dot(0,0,r,'url(#shine)')+logo(i,0,0,r/27)
    s+=f'<g stroke="#060712" stroke-width="4" paint-order="stroke">'+text(0,r+20,f'{names[i]} {percent[i]}%',14,white,700,'middle')+'</g>'
    s+=orbit(r+13,r+8,i*85,6+i)+dot(0,0,3,'#eef3ff')+'</g></g>'
s+='</g>'
for n,path,d in [('Voluma','M-120 76 L1100 47',14),('Personal-Portfolio','M-220 524 L1130 517',19)]:
    s+=f'<g transform="translate(0 0)"><animateMotion path="{path}" dur="{d}s" begin="-{4 if d==14 else 13}s" repeatCount="indefinite"/><path d="M-132 2L0 -1.5V1.5Z" fill="url(#tail)"/>'+dot(0,0,3.8,'white')+text(9,-7,n,13,white,600)+'</g>'
panel('solar',960,568,'Tushar Sharma • Solar system',s)
def label(s,x=38,y=54):
    return text(x,y,s,14,gold,700,spacing=1.7)
s=label('THE SUN')+text(38,112,'Tushar Sharma',36,white,800,mono=False)+text(38,152,'I build embedded systems, IoT devices and web apps.',20,'#d0d6e7',mono=False)+text(38,208,'{} followers  ·  {} repositories  ·  ★ {} stars'.format(*counts),16,gray)+portrait(849,125,70)
panel('sun',960,250,'Tushar Sharma',s)
for i,n in enumerate(repos):
    c=colors[names.index(langs[i])] if langs[i] in names else '#aab4ca'
    s=label('MOON 0'+str(i+1),30,49)+dot(413,46,11,c)+dot(413,46,11,'url(#shine)')+'<ellipse cx="413" cy="46" rx="20" ry="5" transform="rotate(-12 413 46)" fill="none" stroke="#ced9ef" stroke-width=".8"/>'
    s+=text(30,99,n,21,white,700)+text(30,134,descs[i],17,'#c9d1e3',mono=False)+text(30,193,f'★ {stars[i]}',16,gray)
    s+='<path d="M95 180v5h12v-5m-6 5v7" fill="none" stroke="#b4bdd2" stroke-width="1.6"/>'+dot(95,179,2,gray)+dot(107,179,2,gray)+dot(101,193,2,gray)+text(117,193,forks[i],16,gray)
    if langs[i]:s+=dot(167,188,6,c)+text(181,193,langs[i],15,gray)
    panel('moon'+str(i+1),474,222,n,s)
s=label('PLANETS')
for i,(n,c,p) in enumerate(zip(names,colors,percent)):
    y=109+i*40
    s+=dot(52,y,14,c)+logo(i,52,y,.6)+text(77,y+6,n,17,white,700,mono=False)+text(921,y+6,str(p)+'%',16,gray,600,'end')
    for w,col in [(585,'#252938'),(round(585*p/max(1,max(percent))),c)]:
        s+=f'<rect x="255" y="{y-9}" rx="9" width="{w}" height="18" fill="{col}"/>'
panel('planets',960,274,'Language shares by bytes',s)
s=label('ORBIT LOG · 26 WEEKS')
for y,row in enumerate(grid):
    for x,k in enumerate(row):
        c=['#191e31','#2c407c','#465dcc','#8491ff','#ffda78'][int(k)]
        s+=f'<rect x="{38+x*18}" y="{93+y*18}" width="15" height="15" rx="3" fill="{c}"/>'
for i,(key,value) in enumerate(zip(['CURRENT STREAK','BEST STREAK · PAST YEAR','CONTRIBUTIONS THIS YEAR'],metrics)):
    s+=text(570,86+i*64,key,14,gray,spacing=1)+text(570,114+i*64,str(value)+(' days' if i<2 else ''),25,white,800,mono=False)
panel('log',960,274,'GitHub activity',s)

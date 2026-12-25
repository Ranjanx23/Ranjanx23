"""Clickable SVG tiles for GitHub's image-only Markdown renderer."""
import random,re
from scenes import trail,emblem,grid
from html import escape,unescape
from urllib.parse import quote
from generate_assets import BASE,USER,box,txt,path,svg,panel,icon,node,R,W,P,M,D,ElementTree

REPOS=BASE+'?tab=repositories'
SOURCE=BASE+'/'+USER
GSoC='https://summerofcode.withgoogle.com/'
SEARCH='https://github.com/search?q=author%3A'+USER
LINKED='https://www.linkedin.com/in/ranjanx08'
def skyline():
    rng=random.Random(23)
    b=box(0,0,1000,195,'url(#sky)')
    for _ in range(90):
        x,y=rng.randrange(1000),rng.randrange(120)
        b+=box(x,y,2,2,rng.choice([R,P,D]),'class="breathe"')
    b+=box(490,-90,500,350,'url(#halo)')
    for y in range(-60,61,4):
        w=round((62**2-y**2)**.5)
        b+=box(740-w,84+y,w*2,4 if y<0 else 3 if y<28 else 2,('#ffb7a1' if y<-35 else '#ff6563' if y<0 else R if y<20 else '#da0528'))
    for layer,c in enumerate(['#4e0818','#23030d','#090208']):
        step=13+layer*8
        for x in range(0,1000,step):
            top=rng.randrange(74+layer*14,136+layer*8)
            if 640<x<810: top+=30
            if x in (522,870,377):top=54
            b+=box(x,top,step-1,188-top,c)
            if rng.random()<.28:
                b+=box(x+4,top-9,7,9,c)+box(x+6,top-22,2,18,c)+box(x+6,top-23,2,2,R,'class="cursor"')
            if layer:
                for yy in range(top+6,172,10):
                    for xx in range(x+4,x+step-4,7):
                        if rng.random()<.29:b+=box(xx,yy,4,3,rng.choice([R,'#a30a22','#590514']))
    b+=box(0,167,1000,34,'#040105')+box(0,166,1000,2,R)
    b+='<g class="metro">'
    for i in range(4):
        x=105+i*96
        b+=box(x,143,94,21,'#ed1738')+box(x+3,140,88,3,P)+box(x,158,94,4,'#650418')
        for j in range(7):b+=box(x+4+j*13,146,10,9,'#ffe2bc' if j%4 else '#390911')
    b+='</g>'
    b+=txt(32,38,'BLR   /   NIGHT SHIFT',22,W,'font-weight="bold"')+txt(33,64,'OPEN PROJECTS  ↗',16,P)
    for i in range(41): b+=box(24*i,181,12,3,D)
    return svg(196,'Bengaluru • browse projects',b).replace('<defs>', '<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#030106"/><stop offset=".7" stop-color="#93001c"/><stop offset="1" stop-color="#32010e"/></linearGradient>').replace('</style>','@media(prefers-reduced-motion:no-preference){.metro{animation:ride 11s linear infinite;animation-delay:-4s}}@keyframes ride{from{transform:translateX(-500px)}to{transform:translateX(920px)}}</style>')

def assemble(root):
    folder=root/'assets'
    read=lambda key:(folder/(key+'.svg')).read_text()
    md=(root/'README.md').read_text()
    parts=md.strip().split('\n\n')
    def tile(key,label,url,width=100,data=None):
        if data:
            ElementTree.fromstring(data)
            (folder/(key+'.svg')).write_text(data+'\n')
        return f'<a href="{escape(url)}" title="{escape(label)}"><img width="{width}%" src="./assets/{key}.svg" alt="{escape(label)}"></a>'
    def section(name,cmd,num,url,extra=''):
        data=panel(name,cmd,num,74,(trail(601,33,20) if not extra else '')+txt(870,43,'↗',21,P)+txt(605,42,extra,15,M))
        return tile('section-'+name,name+' • '+cmd,url,data=data)
    def row(links):
        return '<p align="center">'+''.join(links)+'</p>'
    def dock(prefix,links):
        buttons=[]
        for i,(label,url) in enumerate(links):
            b=box(3,2,238,54,'#240410',f'stroke="{D}"')+box(4,2,29,3,R)+txt(19,36,label,20,W)+txt(209,36,'↗',20,P)
            buttons.append(tile(prefix+str(i),label,url,25,svg(59,label,b,245)))
        return row(buttons)
    out=[tile('hero','YUG • Ranjan Kumar Sahu • '+USER+' • Portfolio source',BASE+'/My_portfolio'),tile('night','Bengaluru • All projects',REPOS,data=skyline()),dock('nav-', [('PROJECTS',REPOS),('PULL REQUESTS',SEARCH+'&type=pullrequests'),('LINKEDIN',LINKED),('SOURCE',SOURCE)])]
    out.append(section('about','git log --graph',1,SOURCE+'/commits/main'))
    commits=re.findall(r'\]\((https://github.com/[^)]+/commit/[^)]+)\)',md)
    urls=[GSoC,*commits,'https://www.bosscoderacademy.com/']
    about=read('about')
    rows=[]
    for i,url in enumerate(urls):
        y=102+44*i
        vals=[unescape(t) for t in re.findall(f'<text [^>]*y="{y+6}"[^>]*>([^<]+)',about)]
        sha,line=vals
        tag=re.search(f'<text [^>]*y="{y+5}"[^>]*>([^<]+)',about)[1]
        x=63 if 0<i<5 else 43
        b=box(0,0,1000,54,'#0b0104' if i%2 else '#030001')+path('M43 0V54'+(' M63 0V54' if 0<i<5 else ' M43 27L63 47V54' if i==0 else ' M63 0L43 27' if i==5 else ''), '#9c1027',3)
        b+=node(x,27)+txt(85,33,sha,17,P)+box(170,11,80,31,'#320810')+txt(210,32,tag,16,P,'text-anchor="middle"')+txt(266,33,line,19)+txt(956,33,'↗',19,R)
        rows.append(tile('log-'+str(i),line,url,data=svg(54,line,b)))
    out.append('<p>'+ '<br>'.join(rows)+'</p>')
    out.append(section('stack','ls ~/stack',2,REPOS,'■ IN USE  □ LEARNING'))
    tech=[('Java',BASE+'/JAVA_LAB_QUESTIONS'),('Python',BASE+'/AI-model'),('JavaScript',BASE+'/touchgrass-ai'),('HTML',BASE+'/web_dev_assignment'),('CSS',BASE+'/My_portfolio'),('React','https://react.dev/learn'),('Node.js',BASE+'/touchgrass-ai'),('Git',SOURCE+'/commits/main'),('GitHub',BASE),('VS Code','https://code.visualstudio.com/'),('Terminal','https://cli.github.com/'),('Agentic AI',BASE+'/AI-model'),('REST APIs',BASE+'/CP_HUD'),('Ollama',BASE+'/touchgrass-ai'),('Express',BASE+'/touchgrass-ai')]
    for k,(label,a,z) in enumerate([('Programming',0,3),('Web dev',3,7),('Dev tools',7,11),('AI + APIs',11,15)]):
        tiles=[tile('category-'+str(k),label,REPOS,20,svg(62,label,txt(9,37,label,17,P),200))]
        for name,url in tech[a:z]:
            learn=name in ('React','Agentic AI')
            width=260 if k==0 else 200
            b=box(4,3,width-9,55,'#110408',f'stroke="{D}"')+icon(name,15,16)+txt(54,37,name,18)+box(width-22,11,8,8,'none' if learn else R,f'stroke="{P}" class="breathe"')
            tiles.append(tile('tool-'+name.lower().replace(' ','-'),name+(' • learning' if learn else ''),url,26 if k==0 else 20,svg(62,name,b,width)))
        out.append('<p>'+''.join(tiles)+'</p>')
    out.append(section('stats','git status',3,SOURCE+'/actions'))
    stats=read('stats')
    offsets=[m.start() for m in re.finditer(r'<rect [^>]*fill="#0e0306"',stats)]+[stats.rindex('<rect width="100%"')]
    assert len(offsets)==10
    links=[SEARCH+'&type=commits',SEARCH+'&type=pullrequests',SEARCH+'+is%3Amerged&type=pullrequests',SEARCH+'&type=issues',REPOS+'&sort=stargazers',REPOS]+[BASE+'#year-list-container']*3
    numbers=re.search(r'Public GitHub statistics • ([^"]+)',md)[1].split(', ')+re.search(r'annual contributions: \[([^]]+)',md)[1].split(', ')
    tiles=[]
    for i,url in enumerate(links):
        x,y=34+i%3*316,84+i//3*103
        body=stats[offsets[i]:offsets[i+1]]
        label=re.search('<text [^>]+>([^<]+)',body)[1]
        data=svg(101,label,f'<g transform="translate({6-x} {4-y})">'+body+'</g>'+txt(276,32,'↗',19,P)+emblem(i),312)
        data=re.sub(r'<style>.*?</style>',re.search(r'<style>.*?</style>',stats,re.S)[0],data,flags=re.S)
        tiles.append(tile('metric-'+str(i),numbers[i] if i<6 else label+' '+numbers[i],url,33,data))
        if i%3==2:out.append(row(tiles));tiles=[]
    langs=read('languages')
    out.append(tile('lang-title','Languages',REPOS,data=svg(51,'Languages',txt(34,35,'Languages',21)+txt(620,35,'SOURCE BYTES   /   OPEN REPOS ↗',16,M))))
    bars=[]
    for i,match in enumerate(re.finditer(r'<text x="34" y="(\d+)" font-size="17"[^>]*>([^<]+)',langs)):
        y,name=match.groups()
        body=langs[match.start():].split('<rect width="100%"')[0].split('<text x="34"',2)[1]
        body='<text x="34"'+body
        percent=re.findall(r'>([\d.]+%)<',body)[0]
        bars.append(tile('lang-'+str(i),name+' '+percent,REPOS+'&language='+quote(name.lower()),data=svg(36,name,f'<g transform="translate(0 {25-int(y)})">'+body+'</g>')))
    if bars:out.append('<p>'+'<br>'.join(bars)+'</p>')
    out.append(tile('contributions',re.search('alt="([^"]+)"',parts[5])[1],BASE+'#year-list-container'))
    out.append(tile('projects','Browse all projects',REPOS,data=grid()))
    out.extend(p for p in parts if 'src="./assets/project-' in p or p.startswith('**Live demo'))
    out.append(section('open_source','git log --all',6,SEARCH+'&type=pullrequests'))
    activity=read('activity')
    links=re.findall(r'\]\((https://github.com/[^)]+/(?:pull|issues)/\d+)\)',md)
    rows=[]
    for i,url in enumerate(links):
        y=107+i*68
        texts=''.join(re.findall(f'<text [^>]*y="(?:{y}|{y+25})"[^>]*>[^<]*</text>',activity))
        b=path('M46 0V72',D,3)+node(46,24)+f'<g transform="translate(0 {30-y})">'+texts+'</g>'
        rows.append(tile('event-'+str(i),url.split('github.com/')[1],url,data=svg(72,url,b)))
    if rows:out.append('<p>'+'<br>'.join(rows)+'</p>')
    out.append(tile('goal','GSoC preparation',GSoC,data=svg(58,'GSoC',txt(35,36,'GOAL   Prepare for GSoC through open-source contributions  ↗',19,P))))
    out.append(section('connect','whoami --links',7,LINKED))
    out.append(dock('social-', [('GITHUB',BASE),('LINKEDIN',LINKED),('CODECHEF','https://www.codechef.com/users/iyug'),('CODEFORCES','https://codeforces.com/profile/iyug')]))
    out.append(tile('footer','View the latest profile refresh',SOURCE+'/actions/workflows/update-profile.yml'))
    out.append(md[md.index('<details>'):].strip())
    (root/'README.md').write_text('\n\n'.join(out)+'\n')

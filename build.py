"""NovaTV – Python 3.10+ and curl. No external Python dependencies."""
import json,re,os,unicodedata,datetime,sys
from pathlib import Path
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
from probe import check,fetch
import vod
SOURCES={'all':'https://url.prds.cc/paratv?res=highest','adap':'https://url.prds.cc/paratv','doubo':'https://cdn.jsdelivr.net/gh/streamline-iptv/iptv-playlists@dist/countries/fr.m3u','pluto':'https://raw.githubusercontent.com/BuddyChewChew/app-m3u-generator/main/playlists/plutotv_fr.m3u'}
EPG='https://epgshare01.online/epgshare01/epg_ripper_FR1.xml.gz'
TNT="TF1|France 2|France 3|France 4|France 5|M6|Arte|LCP|W9|TMC|TFX|Gulli|BFM TV|CNews|LCI|France Info|CStar|T18|NOVO19|TF1 Séries Films|L'Équipe|6ter|RMC Story|RMC Découverte|RMC Life".split('|')
GROUPS=['TNT','Régions','Généralistes','Cinéma','Séries','Sport','Auto & moto','Découverte','Info','Divertissement','Jeunesse','Musique']
def key(s):
    return re.sub('[^a-z0-9+]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
def clean(s):
    return re.sub(r'[\x00-\x1f"<>]','',s).strip()[:140]
def parse(data):
    info=''
    for line in data.splitlines():
        line=line.strip()
        if line.startswith('#EXTINF:'):info=line
        elif info and line and not line.startswith('#'):
            attrs=dict(re.findall(r'([\w-]+)="([^"]*)"',info))
            name=info.rsplit('",',1)[-1]
            info=''
            if not line.startswith('https://') or re.search(r'[\s"<>]',line):continue
            yield attrs,clean(name),line
def group(name):
    for i,pat in [(6,'topgear|mecanic|automoto|drivetv'),(5,'sport|golf|fifa|tennis|ufc|redbull|foot|nfl|snooker|equipe|wpt|dazn'),(3,'cine|sonyone(?!blacklist)|zyloemotion|screamin|telefilm|film|asylum'),(4,'series|blacklist|novelas|bellelavie|campingparadis'),(8,'info|news|france24|bfm|techco|figaro|talkinfo|europe1|franceinter|publicsenat'),(10,'caillou|adntv|gong|mightyexpress|inazuma|beyblade'),(11,'trace|qwest|vevo'),(7,'doc|nature|voyage|crime|histoire|decouverte|enquete|mayday|capp|capterre|ina$|mystere|alerte|earth|sorcier|reportage|animaux|maternelles')]:
        if re.search(pat,key(name)):return i
    return 9
def collect(inputs):
    out={}
    for src,data in inputs.items():
        for a,label,u in parse(data):
            try:host=urlparse(u).hostname or ''
            except ValueError:continue
            if not any(host==d or host.endswith('.'+d) for d in ['raw.githubusercontent.com','cdn-redge.media','vodfactorychannels.com','cloudfront.net','sfr.net','6cloud.fr','tf1.fr','tv5monde.com','amagi.tv','wurl.tv','wurl.com','akamaized.net','jmp2.uk','infomaniak.com','amazonaws.com','trace.plus','dvmr.fr','digiteka.com']):continue
            if host=='raw.githubusercontent.com' and '/paradise-91/paratv/main/streams/' not in u.lower().replace('/refs/heads/','/'):continue
            if re.search(r'(?i)[?&](token|key|auth|password|signature|expires)=',u):continue
            tag=a.get('group-title','')
            n=int(a.get('tvg-chno','0')) if a.get('tvg-chno','').isdigit() else 0
            name=re.sub(r'\s*\[.*|\s*\(\d+p\).*','',re.sub(r'^\d+\.\s*','',label)).strip()
            g=None
            if src in ['all','adap']:
                if tag not in ['FRANCE','FRANCE.TV','TF1PLUS','RMC-BFM','LEQUIPE.FR','CANALPLUS','FAST','TV5MONDE'] or n==411:continue
                if 126<=n<=152 and n not in [136,149]:continue
                if 364<=n<=373 and n not in [367,368,369]:continue
                if n in [136,149,367,368,369]:g=1
                if 211<=n<=222 or n==235:g=4
                if n in [40,60,70,123,32]:g=2
                if n==233:g=10
            if src=='doubo':
                if 'Australia' in name:continue
                if not re.match('ADN|Arte|BFM|Caillou|Euronews French|France 24( French)?$|Gong|Journal|L.Equipe|L.Équipe|RMC|Sony|Tech|Trace (Urban|Latina)|TV5Monde (Info|Style)|Zylo',name,re.I):continue
                name=name.replace('France 24 French','France 24').replace('Journal du Golf TV','Journal du Golf').replace('BFM Tech & Co','Tech & Co')
            if src=='pluto':
                if 'Charme' in name or tag in ['News','TV Réalité','Nouveau sur Pluto TV']:continue
                g={'Cinéma':3,'Sports & Auto':5,'Animation':10,'Kids':10,'Documentaire':7,'À Binge-Watch':4,'Séries Policières':4,'Musique':11}.get(tag)
                if group(name) in [6,7]:g=group(name)
            k=key(name)
            k={'lachainelequipe':'lequipe','lcppublicsenat':'lcp','bfmtechco':'techco','tv5mondefrancebelgiquesuissemonaco':'tv5monde'}.get(k,k)
            if k in [key(t) for t in TNT]:
                g=0;name=TNT[[key(t) for t in TNT].index(k)]
            elif name.isupper():name=name.title().replace('Bfm','BFM').replace('Rmc','RMC').replace('Tv','TV').replace('Ina','INA')
            name={'bfmnicecotedazur':"BFM Nice Côte d’Azur",'france3cotedazur':"France 3 Côte d’Azur",'tv5monde':'TV5MONDE FBS','canal+enclair':'Canal+ en clair'}.get(k,name)
            if not k or k in ['parispremiere','canal32']:continue
            if g is None:g=group(name)
            if k in ['nina','ungarsunefille','unsigrandsoleil','unvillagefrancais','louislebrocante','lesfillesdacote','heleneetlesgarcons','nosanneespensions','generationsitcoms']:g=4
            if k in ['investigationbyplutotv','homicide','bfmgrandsreportages']:g=7
            logo=a.get('tvg-logo','')
            if not logo.startswith('https://'):logo=''
            res=re.search(r'(\d{3,4})p',label)
            row=dict(name=name,url=u,group=GROUPS[g],logo=clean(logo) if logo else '',src=src,res=int(res[1]) if res else 0)
            out.setdefault(k,{}).setdefault(u,row)
    return out
IDS="TF1|France.2|France.3|France.4|France.5|M6|Arte|LCP-AN-PS|W9|TMC|TFX|Gulli|BFM.TV|CNews|LCI|France.info|CStar|T18|NOVO19|TF1.Séries-Films|L'Equipe|6ter|RMC.STORY|RMC.Découverte".split('|')
GUIDE={key(t):v+'.fr' for t,v in zip(TNT,IDS)}
for v in ["France.3.-.Côte.d'Azur","BFM.NICE.COTE.D'AZUR","RMC.Alerte.Secours","RMC.Mystère","RMC.WOW","RMC.Talk.Info","RMC.Mecanic","France.24","Sport.en.France","TV5.Monde","Le.Figaro.TV","BFM.Business"]:
    GUIDE[key(v)]=v+'.fr'
GUIDE['techco']='TECH.and.CO.fr'
def playlist(rows):
    lines=['#EXTM3U x-tvg-url="'+EPG+'"']
    for r in rows:
        meta=' '.join(k+'="'+str(v)+'"' for k,v in [('tvg-chno',r.get('num')),('tvg-id',r.get('epg')),('tvg-logo',r.get('logo')),('group-title',r['group'] if r.get('num') or r['group']=='Favoris' else 'VOD')] if v)
        lines.extend(['#EXTINF:-1 '+meta+','+r['name'],r['url']])
    return '\n'.join(lines)+'\n'
def choose(c,status):
    rows=[];used=set()
    for k,options in c.items():
        viable=[r for r in options.values() if status.get(r['url'])==2 and r['url'] not in used]
        if not viable:continue
        def rank(r):
            return (status[r['url']], k=='tf1' and 'cdn-redge.media/' in r['url'],min(r['res'],1080),r['src']=='adap' if k!='canal+enclair' else r['src']=='all')
        row=max(viable,key=rank)
        row['test']=status[row['url']]
        row['epg']=GUIDE.get(k,'')
        row['key']=k
        row['backups']=len(viable)-1
        used.add(row['url']);rows.append(row)
    for i,grp in enumerate(GROUPS):
        for j,r in enumerate(sorted([a for a in rows if a['group']==grp],key=lambda t:t['key'])):
            r['num']=TNT.index(r['name'])+1 if grp=='TNT' else i*100+j+1
    return sorted(rows,key=lambda t:t['num'])
def alternatives(selected,c,states):
    result=[]
    taken={r['url'] for r in selected}
    for r in selected:
        k=r['key']
        if r['group']!='TNT' and k!='canal+enclair':continue
        options=[t for u,t in c.get(k,{}).items() if states.get(u)==2 and u not in taken and (urlparse(u).hostname!=urlparse(r['url']).hostname or k=='canal+enclair')]
        if not options:continue
        alt=max(options,key=lambda t:(t['src']=='adap',t['res']))
        taken.add(alt['url'])
        result.append(dict(r,url=alt['url'],name=r['name']+' • secours',group='Secours',num=2000+r['num'],key=k+'-alt',res=alt['res'],src=alt['src']))
    return result

def combined(selected,movies,extra):
    at=next((i for i,r in enumerate(selected) if r['group']!='TNT'),len(selected))
    return selected[:at]+movies+selected[at:]+extra

def save(path,data):
    f=Path(path); tmp=f.with_suffix(f.suffix+'.tmp')
    tmp.write_text(data,encoding='utf8');tmp.replace(f)
def build():
    def source(k):
        return fetch(SOURCES[k],35)
    with ThreadPoolExecutor(4) as pool:
        inputs=dict(zip(SOURCES,pool.map(source,SOURCES)))
    c=collect(inputs)
    urls=list(dict.fromkeys(u for opts in c.values() for u in opts))
    states=check(urls)
    retry=[u for vs in c.values() if not any(states.get(t,0) for t in vs) for u in vs if vs[u]['group'] in ['TNT','Régions','Généralistes','Sport']]
    states.update(check(retry))
    with ThreadPoolExecutor(5) as pool:
        items=vod.selection()
        movies=[r for r,ok in zip(items,pool.map(vod.valid,items)) if ok]
    live=choose(c,states)
    previous=json.loads(Path('catalogue.json').read_text()) if Path('catalogue.json').exists() else {}
    old=previous.get('live',[])
    ntnt=sum(r['group']=='TNT' for r in live)
    if not {'tf1','canal+enclair'} <= {r['key'] for r in live}:raise SystemExit('TF1 ou Canal+ en clair indisponible, conservation de la version précédente')
    if any(r['key']=='tf1' and 'cdn-redge.media/' in r['url'] for r in old) and not any(r['key']=='tf1' and 'cdn-redge.media/' in r['url'] for r in live):
        raise SystemExit('Source principale TF1 indisponible, conservation des deux accès précédents')
    if len(live)<max(30,len(old)*0.7) or ntnt<max(12,sum(r['group']=='TNT' for r in old)-3):raise SystemExit('Sources dégradées, publication annulée')
    if len(movies)<len(previous.get('vod',[]))*.6:movies=previous['vod']
    prefs=json.loads(Path('selection.json').read_text())
    selected=[r for r in live if r['key'] not in prefs['masquer'] and r['group'] not in prefs['groupes_masques']]
    fav=prefs['favoris']
    selected.sort(key=lambda r:fav.index(r['key']) if r['key'] in fav else len(fav))
    if not selected:raise ValueError('Sélection vide')
    extra=alternatives(selected,c,states)
    for path,rows in [('direct',selected+extra),('novatv',combined(selected,movies,extra)),('vod',movies),('tnt',[r for r in live if r['group']=='TNT'])]:
        if rows:save(path+'.m3u',playlist(rows))
    catalog=dict(date=datetime.datetime.now(datetime.timezone.utc).isoformat(),live=live,extra=extra,vod=movies,checked=sum(u in states for u in urls))
    save('catalogue.json',json.dumps(catalog,ensure_ascii=False,separators=(',',':')))
    save('index.html',Path('ui.html').read_text().replace('/*CATALOG*/null',json.dumps(catalog,ensure_ascii=False).replace('<','\\u003c')))
    print(len(live),'directs',ntnt,'TNT',len(movies),'VOD',catalog['checked'],'testés')
if __name__=='__main__':build()

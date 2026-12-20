"""Read-only public providers. Endpoints are code constants, never supplied by the model."""
import gzip
import io
import json
import re
import html
import time
import threading
import unicodedata
import xml.etree.ElementTree as ET
from collections import OrderedDict
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError

USER_AGENT='MANU/0.9.6 (https://github.com/s00r1/MANU)'
LIMIT=1500000
cache=OrderedDict()
cooldown={}
lock=threading.Lock()


class SameHost(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        dest=urlsplit(newurl)
        if dest.scheme!='https' or dest.netloc!=urlsplit(req.full_url).netloc:
            raise ValueError('Redirection refusée')
        return super().redirect_request(req,fp,code,msg,headers,newurl)


def fetch(base,params=None,*,body=None,ttl=600,xml=False):
    host=urlsplit(base).hostname
    data=json.dumps(body).encode() if body else None
    url=base+('?'+urlencode(params) if params else '')
    key=(url,data)
    with lock:
        now=time.monotonic()
        if key in cache and cache[key][0]>now:return cache[key][1]
        if cooldown.get(host,0)>now:raise ValueError('Quota temporaire')
    headers={'User-Agent':USER_AGENT,'Accept':'application/rss+xml, application/xml' if xml else 'application/json'}
    if body:headers['Content-Type']='application/json'
    try:
        with build_opener(SameHost()).open(Request(url,data=data,headers=headers),timeout=4.5) as r:
            if r.status!=200:raise ValueError('Réponse incomplète')
            raw=r.read(LIMIT+1)
    except HTTPError as exc:
        if exc.code==429:
            with lock:cooldown[host]=time.monotonic()+max(60,int(exc.headers.get('Retry-After','60')) if exc.headers.get('Retry-After','').isdigit() else 300)
        raise
    if len(raw)>LIMIT:raise ValueError('Réponse trop longue')
    if raw.startswith(bytes((31,139))):
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:raw=stream.read(LIMIT+1)
        if len(raw)>LIMIT:raise ValueError('Réponse décompressée trop longue')
    if xml:
        if b'<!ENTITY' in raw.upper():raise ValueError('XML non accepté')
        value=ET.fromstring(raw)
    else:value=json.loads(raw)
    if len(raw)<220000:
        with lock:
            cache[key]=(time.monotonic()+ttl,value)
            while len(cache)>24:cache.popitem(last=False)
    return value


def clean(text,n=320):
    return ' '.join(re.sub('<[^>]*>',' ',html.unescape(str(text or ''))).split())[:n]


def norm(text):
    return ' '.join(re.findall('[a-z0-9]+',''.join(c for c in unicodedata.normalize('NFKD',text.lower()) if not unicodedata.combining(c))))


def item(source,title,detail='',url='',date=''):
    result={'source':clean(source,80),'titre':clean(title,160)}
    if detail:result['extrait']=clean(detail,500)
    if date:result['date']=clean(date,40)
    if isinstance(url,str) and url.startswith(('https://','http://')):result['url']=url[:480]
    return result


def web(q):
    data=fetch('https://api.firecrawl.dev/v2/search',body={'query':q,'limit':5,'country':'FR'},ttl=300)
    return [item(urlsplit(x['url']).hostname,x['title'],x.get('description'),x['url'])
            for x in data['data']['web'] if x.get('url') and x.get('title')]


def wiki(q,lang='fr'):
    pages=fetch('https://'+lang+'.wikipedia.org/w/api.php',dict(action='query',generator='search',
        gsrsearch=q,gsrlimit=3,gsrnamespace=0,prop='extracts',exintro=1,explaintext=1,exchars=480,format='json'))
    return [item('Wikipédia '+lang,x['title'],x['extract'],'https://'+lang+'.wikipedia.org/?curid='+str(x['pageid']))
            for x in sorted(pages.get('query',{}).get('pages',{}).values(),key=lambda x:x['index']) if x.get('extract')]


def instant(q):
    d=fetch('https://api.duckduckgo.com/',dict(q=q,format='json',no_html=1))
    return [item(d.get('AbstractSource') or 'DuckDuckGo',d.get('Heading') or q,d['Abstract'],d.get('AbstractURL'))] if d.get('Abstract') else []


def wiby(q):
    rows=fetch('https://wiby.me/json/',{'q':q})
    return [item('Wiby',x.get('Title'),x.get('Snippet') or x.get('Description'),x.get('URL')) for x in rows[:3]]


SPORT={'Franceinfo sport':'https://www.franceinfo.fr/sports.rss','Le Monde sport':'https://www.lemonde.fr/sport/rss_full.xml','Le Monde football':'https://www.lemonde.fr/football/rss_full.xml'}
FEEDS={'franceinfo':'https://www.franceinfo.fr/titres.rss','Le Monde':'https://www.lemonde.fr/rss/une.xml',
       'France 24':'https://www.france24.com/fr/rss','France Inter':'https://www.radiofrance.fr/franceinter/rss'}


def news(q='',source='Google Actualités',days=4):
    feeds={**FEEDS,**SPORT}
    if source in feeds:
        root=fetch(feeds[source],ttl=180,xml=True)
    else:
        path='https://news.google.com/rss'
        params={'hl':'fr','gl':'FR','ceid':'FR:fr'}
        if q:
            params['q']=q+' when:'+str(days)+'d'
            path+='/search'
        root=fetch(path,params,xml=True,ttl=180)
    now=datetime.now(timezone.utc)
    items=[]
    for entry in root.findall('.//item'):
        try:date=parsedate_to_datetime(entry.findtext('pubDate','')).astimezone(timezone.utc)
        except (ValueError,TypeError,OverflowError):continue
        if not now-timedelta(days=days)<=date<=now+timedelta(minutes=5):continue
        name=entry.findtext('source') or source
        title=entry.findtext('title','').removesuffix(' - '+name)
        if not title:continue
        items.append(item(name,title,'' if source not in feeds else clean(entry.findtext('description'),220),
                          entry.findtext('link'),date.isoformat(timespec='minutes')))
    return sorted(items,key=lambda row:row['date'],reverse=True)[:8]


def sky(code):
    if code is None:return 'inconnu'
    for limit,label in [(0,'clair'),(1,'peu nuageux'),(2,'partiellement nuageux'),(3,'couvert'),
                        (48,'brouillard'),(55,'bruine'),(57,'bruine verglaçante'),(65,'pluie'),
                        (67,'pluie verglaçante'),(77,'neige'),(82,'averses'),(86,'averses de neige'),
                        (95,'orage'),(99,'orage avec grêle')]:
        if code<=limit:return label
    return 'inconnu'


def weather(city,country='',mode='meteo',days=7):
    params=dict(name=city,count=6,language='fr')
    if country:params['countryCode']=country
    places=fetch('https://geocoding-api.open-meteo.com/v1/search',params,ttl=86400).get('results',[])
    if not places:return []
    exact=[p for p in places if norm(p['name'])==norm(city)]
    p=(exact or places)[0]
    if country and p.get('country_code')!=country:return []
    where=', '.join(filter(None,[p['name'],p.get('admin1'),p.get('country')]))
    geo=dict(latitude=p['latitude'],longitude=p['longitude'],timezone='auto')
    if mode=='mer':
        x=fetch('https://marine-api.open-meteo.com/v1/marine',dict(**geo,current='wave_height,wave_period,sea_surface_temperature'),ttl=900)
        c=x['current']
        if c.get('wave_height') is None:return []
        return [item('Open-Meteo Marine',where,f"Vagues {c['wave_height']} m, période {c['wave_period']} s, eau {c['sea_surface_temperature']} °C",date=c['time'])]
    if mode=='horaire':
        x=fetch('https://api.open-meteo.com/v1/forecast',dict(**geo,hourly='temperature_2m,precipitation_probability,weather_code',forecast_days=2),ttl=600)
        h=x['hourly']
        return [item('Open-Meteo',where+' '+date,', '.join(
            f"{h['time'][i][-5:]} {h['temperature_2m'][i]} °C {sky(h['weather_code'][i])} pluie {h['precipitation_probability'][i]} %"
            for i in range(j,min(j+6,len(h['time'])))),date=date)
            for j in range(0,len(h['time']),6) for date in [h['time'][j][:10]]]
    if mode=='air':
        x=fetch('https://air-quality-api.open-meteo.com/v1/air-quality',
                dict(**geo,current='european_aqi,pm2_5,pm10,ozone,nitrogen_dioxide'),ttl=900)
        return [item('Open-Meteo / CAMS',where,'Indice européen et concentrations en µg/m³ '+str(x['current']),date=x['current']['time'])]
    daily='weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max,sunrise,sunset'
    data=fetch('https://api.open-meteo.com/v1/forecast',dict(**geo,daily=daily,forecast_days=days,
               current='temperature_2m,apparent_temperature,weather_code,wind_speed_10m,relative_humidity_2m'),ttl=600)
    c=data['current']
    now=datetime.now(timezone.utc)+timedelta(seconds=data['utc_offset_seconds'])
    if abs((datetime.fromisoformat(c['time'])-now.replace(tzinfo=None)).total_seconds())>10800:return []
    results=[item('Open-Meteo',where+' · '+data['timezone'],f"{sky(c['weather_code'])}, {c['temperature_2m']} °C, ressenti {c['apparent_temperature']} °C, vent {c['wind_speed_10m']} km/h, humidité {c['relative_humidity_2m']} %",date=c['time'])]
    d=data['daily']
    for i,day in enumerate(d['time']):
        results.append(item('Open-Meteo',where,
            f"{sky(d['weather_code'][i])}, min {d['temperature_2m_min'][i]} °C, max {d['temperature_2m_max'][i]} °C, précipitations {d['precipitation_probability_max'][i]} %, vent max {d['wind_speed_10m_max'][i]} km/h, lever {d['sunrise'][i][-5:]}, coucher {d['sunset'][i][-5:]}",date=day))
    return results


def team_match(q):
    q=' '+norm(q)+' '
    if any(w in q for w in (' marseille ',' om ',' o m ')):return 'Marseille','176'
    if any(w in q for w in (' nantes ',' fcna ',' fcn ')):return 'Nantes','165'
    return None


def football(q,league,kind,zone):
    club=team_match(q)
    if not re.fullmatch(r'[a-z]{3}\.[1-3]',league or ''):league='fra.1'
    root='https://site.api.espn.com/apis/site/v2/sports/soccer/'
    if club:
        for league in dict.fromkeys([league,'fra.1','fra.2']):
            teams=fetch(root+league+'/teams',ttl=86400)['sports'][0]['leagues'][0]['teams']
            if any(str(x['team']['id'])==club[1] for x in teams):break
        else:return []
    if kind=='classement':
        data=fetch('https://site.api.espn.com/apis/v2/sports/soccer/'+league+'/standings',ttl=300)
        rows=[]
        for e in data['children'][0]['standings']['entries']:
            if club and str(e['team']['id'])!=club[1]:continue
            stats={x['name']:x['displayValue'] for x in e['stats']}
            rows.append(item('ESPN '+league,e['team']['displayName'],
                f"rang {stats['rank']}, {stats['points']} points, {stats['gamesPlayed']} matchs disputés"))
        return rows
    if club:
        url=root+league+'/teams/'+club[1]+'/schedule'
        events=fetch(url,{'fixture':'true'} if kind=='calendrier' else None,ttl=120)['events']
    else:
        today=datetime.now(zone).date()
        start=today if kind=='calendrier' else today-timedelta(days=7)
        end=today+timedelta(days=14) if kind=='calendrier' else today
        events=fetch(root+league+'/scoreboard',{'dates':f'{start:%Y%m%d}-{end:%Y%m%d}','limit':60},ttl=120)['events']
    rows=[]
    for event in events:
        c=event['competitions'][0]
        state=c['status']['type']['state']
        at=datetime.fromisoformat(event['date'].replace('Z','+00:00')).astimezone(zone)
        if (state=='pre')!=(kind=='calendrier'):continue
        if state=='pre' and at<datetime.now(zone):continue
        teams=sorted(c['competitors'],key=lambda t:t['homeAway']!='home')
        def team(t):
            score=t.get('score')
            if isinstance(score,dict):score=score.get('displayValue')
            return t['team']['displayName']+(' '+str(score) if state!='pre' and score is not None else '')
        rows.append(item('ESPN '+league,' – '.join(map(team,teams)),c['status']['type']['description'],date=at.isoformat(timespec='minutes')))
    return sorted(rows,key=lambda x:x['date'],reverse=kind!='calendrier')[:8]


def special(kind,q,country,year,base,target):
    if kind=='devises':
        if not all(re.fullmatch('[A-Z]{3}',v) for v in (base,target)):return []
        d=fetch('https://api.frankfurter.dev/v1/latest',dict(base=base,symbols=target),ttl=3600)
        return [item('Frankfurter',f"1 {base} = {d['rates'][target]} {target}",date=d['date'])]
    if kind=='feries' and country in ('','FR'):
        dates=fetch(f'https://calendrier.api.gouv.fr/jours-feries/metropole/{year}.json',ttl=86400)
        return [item('calendrier.api.gouv.fr',name,'France métropolitaine',date=date) for date,name in dates.items()]
    if kind=='feries':
        rows=fetch(f'https://date.nager.at/api/v3/PublicHolidays/{year}/{country or "FR"}',ttl=86400)
        return [item('Nager.Date',x['localName'],str(x.get('counties') or 'national'),date=x['date']) for x in rows]
    if kind=='commune':
        rows=fetch('https://geo.api.gouv.fr/communes',dict(nom=q,limit=4,boost='population'))
        return [item('API Géo France',x['nom'],str(x)) for x in rows]
    if kind=='entreprise':
        rows=fetch('https://recherche-entreprises.api.gouv.fr/search',dict(q=q,per_page=4))
        return [item('Annuaire des entreprises',x['nom_complet'],f"SIREN {x['siren']}, commune {x['siege'].get('libelle_commune')}, état {x.get('etat_administratif')}, activité {x.get('activite_principale')}") for x in rows['results']]
    if kind=='donnees':
        rows=fetch('https://www.data.gouv.fr/api/1/datasets/',dict(q=q,page_size=4))
        return [item('data.gouv.fr',x['title'],x['description'],x.get('page'),x.get('last_modified')) for x in rows['data']]
    if kind=='dictionnaire':
        pages=fetch('https://fr.wiktionary.org/w/api.php',dict(action='query',prop='extracts',explaintext=1,exchars=4500,titles=q.lower(),format='json'))
        result=[]
        for page in pages['query']['pages'].values():
            text=page.get('extract','')
            sense=re.split(r'=== (?:Nom commun(?: 1)?|Verbe|Adjectif|Adverbe) ===',text)
            if text:result.append(item('Wiktionnaire',page['title'],sense[1] if len(sense)>1 else text))
        return result
    if kind=='livres':
        rows=fetch('https://openlibrary.org/search.json',dict(q=q,limit=5))
        return [item('Open Library',x['title'],str(x.get('author_name',[])[:3]),'https://openlibrary.org'+x['key'],x.get('first_publish_year')) for x in rows['docs']]
    if kind=='science':
        rows=fetch('https://api.crossref.org/works',dict(query=q,rows=4,select='title,DOI,issued,publisher'))
        return [item('Crossref',' '.join(x['title']),x.get('publisher'),'https://doi.org/'+x['DOI'],str(x['issued']['date-parts'][0])) for x in rows['message']['items'] if x.get('title')]
    if kind=='series':
        rows=fetch('https://api.tvmaze.com/search/shows',dict(q=q))
        return [item('TVmaze',x['show']['name'],x['show'].get('summary'),x['show']['url'],x['show'].get('premiered')) for x in rows[:4]]
    if kind in ('musique','podcast','film'):
        rows=fetch('https://itunes.apple.com/search',dict(term=q,country=country or 'FR',limit=5,media={'musique':'music','podcast':'podcast','film':'movie'}[kind]))
        return [item('iTunes',x.get('trackName') or x.get('collectionName'),str(x.get('artistName'))+' '+str(x.get('longDescription') or x.get('collectionName') or ''),x.get('trackViewUrl'),x.get('releaseDate')) for x in rows['results']]
    if kind=='logiciels':
        rows=fetch('https://api.github.com/search/repositories',dict(q=q,per_page=4))
        return [item('GitHub',x['full_name'],x['description'],x['html_url'],x['updated_at']) for x in rows['items']]
    if kind=='archives':
        rows=fetch('https://archive.org/advancedsearch.php',dict(q=q,rows=4,output='json'))
        return [item('Internet Archive',x.get('title'),x.get('creator'),'https://archive.org/details/'+x['identifier'],x.get('date')) for x in rows['response']['docs']]
    if kind=='seismes':
        rows=fetch('https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson',ttl=300)
        return [item('USGS',p['title'],'Magnitude ≥ 4,5 sur 24 h',p['url'],datetime.fromtimestamp(p['time']/1000,timezone.utc).isoformat()) for p in (x['properties'] for x in rows['features'][:8])]
    if kind=='f1':
        r=fetch('https://api.jolpi.ca/ergast/f1/current/last/results.json',ttl=600)['MRData']['RaceTable']['Races'][0]
        return [item('Jolpica F1',r['raceName'],f"{x['position']}. {x['Driver']['givenName']} {x['Driver']['familyName']} ({x['Constructor']['name']})",date=r['date']) for x in r['Results'][:10]]
    if kind=='aliment' and re.fullmatch(r'\d{8,14}',q):
        d=fetch('https://world.openfoodfacts.org/api/v2/product/'+q+'.json',{'fields':'product_name,brands,nutriscore_grade,ingredients_text_fr'})
        p=d['product']
        return [item('Open Food Facts',p['product_name'],str(p))]
    return []


def extra(kind,q,country):
    if kind=='recherche_scientifique':
        data=fetch('https://api.openalex.org/works',{'search':q,'per_page':4,'select':'title,doi,publication_year,cited_by_count'})
        return [item('OpenAlex',x['title'],str(x['cited_by_count'])+' citations',x.get('doi'),x.get('publication_year')) for x in data['results']]
    if kind=='wikidata':
        data=fetch('https://www.wikidata.org/w/api.php',dict(action='wbsearchentities',search=q,language='fr',format='json',limit=5))
        return [item('Wikidata',x['label'],x.get('description'),x.get('concepturi')) for x in data['search']]
    if kind=='tech':
        data=fetch('https://hn.algolia.com/api/v1/search',dict(query=q,tags='story',hitsPerPage=5))
        return [item('Hacker News',x.get('title'),'Discussion communautaire',x.get('url'),x.get('created_at')) for x in data['hits']]
    if kind in ('population','pib'):
        code='SP.POP.TOTL' if kind=='population' else 'NY.GDP.MKTP.CD'
        data=fetch('https://api.worldbank.org/v2/country/'+(country or 'FR')+'/indicator/'+code,dict(format='json',per_page=6))
        return [item('Banque mondiale',x['country']['value'],str(x['value'])+(' habitants' if kind=='population' else ' USD courants'),date=x['date']) for x in data[1] if x['value'] is not None]
    if kind=='npm' and re.fullmatch('[a-z0-9._-]{1,90}',q):
        d=fetch('https://registry.npmjs.org/'+q+'/latest')
        return [item('npm',d['name']+' '+d['version'],d.get('description'),d.get('homepage'))]
    if kind=='stackoverflow':
        rows=fetch('https://api.stackexchange.com/2.3/search/advanced',dict(site='stackoverflow',q=q,pagesize=4,sort='relevance'))
        return [item('Stack Overflow',x['title'],'Question, '+str(x['answer_count'])+' réponses',x['link']) for x in rows['items']]
    if kind in ('vacances','carburant'):
        if not re.fullmatch(r"[\wÀ-ÿ ’'-]{1,65}",q):return []
        city=q.replace('’',"'").strip()
        if kind=='vacances':
            data=fetch('https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-calendrier-scolaire/records',
                       dict(where=f'location="{city.title()}" AND end_date>=now()',order_by='start_date asc',limit=8))
            from zoneinfo import ZoneInfo
            def local(value):return datetime.fromisoformat(value).astimezone(ZoneInfo('Europe/Paris')).date()
            return [item('Éducation nationale',x['description'],f"{x['location']} {x['zones']} du {local(x['start_date'])} à la reprise du {local(x['end_date'])}") for x in data['results']]
        fuels=['gazole','sp95','sp98','e10','e85','gplc']
        columns=['adresse','ville','cp']+[f+'_'+k for f in fuels for k in ('prix','maj','rupture_debut')]
        data=fetch('https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/prix-des-carburants-en-france-flux-instantane-v2/records',
                   dict(select=','.join(columns),where=f'ville like "{city}"',limit=15),ttl=900)
        rows=[]
        for x in data['results']:
            if norm(x['ville'])!=norm(city):continue
            prices=[]
            for fuel in fuels:
                date=x.get(fuel+'_maj')
                if not date or not x.get(fuel+'_prix') or x.get(fuel+'_rupture_debut'):continue
                if datetime.fromisoformat(date)<datetime.now(timezone.utc)-timedelta(days=10):continue
                prices.append(f"{fuel} {x[fuel+'_prix']} €/l le {date[:10]}")
            if prices:rows.append(item('Ministère de l’Économie',x['adresse']+' '+x['ville'],', '.join(prices)))
        return rows
    return []

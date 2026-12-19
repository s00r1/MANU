"""Radio Browser queries. Keep user speech, profiles and credentials out of requests."""
import ipaddress
import json
import random
import re
import socket
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

HOSTS=('de1','fi1','de2')
FIELDS={'countrycode':'Code pays ISO 3166 à deux lettres, par exemple JP ou BR.',
        'language':'Nom anglais de la langue parlée, par exemple arabic ou portuguese.',
        'tag':'Genre musical ou thème en anglais, par exemple jazz, reggae, news ou sport.',
        'name':'Nom de la station recherchée, uniquement si un nom précis est demandé.'}

def filters(data):
    out={}
    for key in FIELDS:
        value=data.get(key)
        if not isinstance(value,str):continue
        value=' '.join(value.split())[:80]
        if not value or '://' in value:continue
        if key in ('language','tag'):value=value.lower()
        if key=='countrycode':
            if not re.fullmatch('[a-zA-Z]{2}',value):continue
            value=value.upper()
        out[key]=value
    return out


def search(criteria):
    params=filters(criteria)
    if not params:return []
    params.update(hidebroken='true',limit=24,order='clickcount',reverse='true')
    if 'language' in params:params['languageExact']='true'
    hosts=list(HOSTS)
    random.shuffle(hosts)
    for host in hosts[:2]:
        try:
            url='https://'+host+'.api.radio-browser.info/json/stations/search?'+urlencode(params)
            request=Request(url,headers={'User-Agent':'MANU/0.9.4 (NanoPi web radio)'})
            with urlopen(request,timeout=4) as response:
                rows=json.loads(response.read(524288))
            if not isinstance(rows,list):continue
            choices=[]
            for row in rows:
                if not isinstance(row,dict) or not row.get('lastcheckok',1):continue
                if 'countrycode' in params and row.get('countrycode')!=params['countrycode']:continue
                stream=row.get('url_resolved') or row.get('url')
                if not isinstance(stream,str) or len(stream)>2048:continue
                if any(u==stream for _,u in choices):continue
                name=re.sub(r'[^\w +.%-]',' ',str(row.get('name') or 'Radio'))[:60].strip()
                choices.append((name or 'Radio',stream))
            return choices
        except (ValueError,OSError):continue
    return []


def public_stream(url):
    try:
        if any(ord(x)<33 for x in url) or '\\' in url:return False
        p=urlsplit(url)
        if p.scheme not in ('http','https') or not p.hostname or p.username is not None:return False
        addresses=socket.getaddrinfo(p.hostname,p.port or 80,type=socket.SOCK_STREAM)
        return bool(addresses) and all(ipaddress.ip_address(a[4][0]).is_global and
                                       not ipaddress.ip_address(a[4][0]).is_multicast for a in addresses)
    except (OSError,ValueError,UnicodeError):return False


def simple_query(q):
    """Fast local path for common French requests. Other combinations go to Gemini."""
    countries={'japon':'JP','maroc':'MA','france':'FR','algerie':'DZ','bresil':'BR','espagne':'ES',
               'allemagne':'DE','tunisie':'TN','canada':'CA','italie':'IT','etats unis':'US',
               'royaume uni':'GB','jamaique':'JM','senegal':'SN','turquie':'TR','inde':'IN',
               'coree du sud':'KR','portugal':'PT','mexique':'MX','belgique':'BE','suisse':'CH'}
    languages={'arabe':'arabic','francais':'french','anglais':'english','espagnol':'spanish',
               'portugais':'portuguese','italien':'italian','allemand':'german','japonais':'japanese',
               'turc':'turkish','russe':'russian','chinois':'chinese','coreen':'korean'}
    genres={'infos':'news','actualites':'news','classique':'classical','musique classique':'classical',
            'hip hop':'hip hop','electro':'electronic','annees 80':'80s','annees 90':'90s',
            'annees 2000':'00s','metal':'metal','rap':'rap','reggae':'reggae','rai':'rai',
            'techno':'techno','blues':'blues','rock':'rock','dance':'dance','country':'country',
            'salsa':'salsa','pop':'pop','soul':'soul','jazz':'jazz','sport':'sports','funk':'funk'}
    result={}
    for key,table in [('countrycode',countries),('language',languages),('tag',genres)]:
        for term in sorted(table,key=len,reverse=True):
            if re.search(r'\b'+term+r'\b',q):
                result[key]=table[term]
                q=re.sub(r'\b'+term+r'\b',' ',q)
                break
    rest=set(q.split())-set('du de d des la le les en au aux depuis une un qui passe musique radio station a ton choix'.split())
    return {} if rest else result

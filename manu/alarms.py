"""Persistent local alarms and French offline commands (no cloud required)."""
import asyncio, contextlib, datetime as dt, logging, math, re, subprocess, time, unicodedata
from array import array
from zoneinfo import ZoneInfo
from .audio import output_audio
from .scenarios import validate_actions
import json
log=logging.getLogger('manu')
UTC=dt.timezone.utc

def clean(text):
    s=unicodedata.normalize('NFKD',str(text).lower())
    return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in s if not unicodedata.combining(c))))

_NUM={'zero':0,'un':1,'une':1,'deux':2,'trois':3,'quatre':4,'cinq':5,'six':6,'sept':7,'huit':8,'neuf':9,'dix':10,'onze':11,'douze':12,'treize':13,'quatorze':14,'quinze':15,'seize':16,'vingt':20,'trente':30,'quarante':40,'cinquante':50,'soixante':60,'cent':100}
def number(text):
    s=clean(text).replace(' et ',' '); words=s.split()
    if len(words)==1 and words[0].isdigit():return int(words[0])
    if s=='demie' or s=='demi':return 30
    if s=='quart':return 15
    if s.startswith('quatre vingt'):
        tail=s[len('quatre vingt'):].strip();return 80+(number(tail) if tail else 0)
    if words and all(w in _NUM for w in words):return sum(_NUM[w] for w in words)
    raise ValueError('nombre non reconnu')

MONTHS='janvier fevrier mars avril mai juin juillet aout septembre octobre novembre decembre'.split()
DAYS='lundi mardi mercredi jeudi vendredi samedi dimanche'.split()
CALENDAR=re.compile(r'\b(?:'+'|'.join(MONTHS+DAYS)+r'|apres demain|semaine prochaine|mois prochain|le \d{1,2} \d{1,2})\b')


def calendar_date(s,today):
    """Resolve unambiguous French dates. Leave other calendars for the model."""
    if len(set(DAYS).intersection(s.split()))>1:
        raise ValueError('Précise un seul jour ou une répétition.')
    if 'apres demain' in s:
        return today+dt.timedelta(days=2)
    if 'demain' in s:
        return today+dt.timedelta(days=1)
    if re.search(r'\b(?:aujourd hui|ce soir)\b',s):
        return today
    match=re.search(r'\b(?:le )?(\d{1,2}) ('+'|'.join(MONTHS)+r') (\d{4})\b',s)
    if match:
        date=dt.date(int(match[3]),MONTHS.index(match[2])+1,int(match[1]))
        if any(day in s.split() and date.weekday()!=i for i,day in enumerate(DAYS)):
            raise ValueError('Le jour et la date ne correspondent pas.')
        return date
    if not any(month in s.split() for month in MONTHS) and 'semaine' not in s:
        days=[i for i,day in enumerate(DAYS) if day in s.split()]
        if len(days)==1 and not re.search(r'\b(?:chaque|tous|prochain|le \d+)\b',s):
            return today+dt.timedelta(days=(days[0]-today.weekday())%7)
    return None


def duration(rest):
    """Return seconds and leftover words. Never discard half of a duration."""
    rest=re.sub(r'^une demi heure\b','trente minutes',rest)
    compact=re.match(r'^(\d+)h(\d{1,2})?\b',rest)
    seconds=0
    if compact:
        seconds=int(compact[1])*3600+int(compact[2] or 0)*60
        rest=rest[compact.end():].strip()
    while rest:
        m=re.match(r'^(?:et )?([a-z0-9 ]+?) (heures?|minutes?|secondes?)\b',rest)
        if not m:break
        scale=3600 if m[2].startswith('heure') else 60 if m[2].startswith('minute') else 1
        seconds+=number(m[1])*scale
        rest=rest[m.end():].strip()
        fraction=re.match(r'^et (?:un |une )?(demie?|quart)\b',rest)
        if fraction and scale>1:
            seconds+=number(fraction[1])*scale//60
            rest=rest[fraction.end():].strip()
    return seconds,rest


def reminder_label(s,anchor,tail):
    before=re.search(r'\brappelle moi (?:de |d )?(.+)',s[:anchor].strip())
    if before and not CALENDAR.search(before[1]) and before[1] not in ('demain','aujourd hui','apres demain'):
        return re.sub(r' (?:demain|aujourd hui|ce soir)$','',before[1]).capitalize()
    return re.sub(r'^(?:pour )?(?:me dire |me rappeler )?(?:que je dois |de |d )?', '',tail).strip().capitalize() or 'Rappel'


def local_timestamp(value,zone):
    """Reject non-existent DST times; use first occurrence of ambiguous times."""
    if value.tzinfo is not None:raise ValueError('heure locale attendue')
    aware=value.replace(tzinfo=ZoneInfo(zone),fold=0);stamp=aware.timestamp()
    if dt.datetime.fromtimestamp(stamp,ZoneInfo(zone)).replace(tzinfo=None)!=value:raise ValueError('cette heure locale n’existe pas (changement d’heure)')
    return stamp

def next_daily(hour,minute,zone,now,weekdays=None):
    today=dt.datetime.fromtimestamp(now,ZoneInfo(zone)).date()
    for i in range(15):
        if weekdays and (today+dt.timedelta(days=i)).weekday() not in weekdays:continue
        candidate=dt.datetime.combine(today+dt.timedelta(days=i),dt.time(hour,minute))
        try:stamp=local_timestamp(candidate,zone)
        except ValueError:continue
        if stamp>now:return stamp
    raise ValueError('prochain réveil introuvable')

class Alarms:
    def __init__(self,store,state=None,clock=time.time):
        self.store=store;self.state=state if state is not None else {};self.clock=clock
        with store.connect() as c:
            c.execute('''CREATE TABLE IF NOT EXISTS alarms(id INTEGER PRIMARY KEY, owner TEXT NOT NULL, label TEXT NOT NULL, due REAL NOT NULL, daily INTEGER NOT NULL, hour INTEGER, minute INTEGER, zone TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', started REAL)''')
            c.execute('CREATE INDEX IF NOT EXISTS alarm_due ON alarms(status,due)')
            if 'actions' not in {r[1] for r in c.execute('PRAGMA table_info(alarms)')}:
                c.execute("ALTER TABLE alarms ADD COLUMN actions TEXT NOT NULL DEFAULT '[]'")
            if 'result' not in {r[1] for r in c.execute('PRAGMA table_info(alarms)')}:
                c.execute("ALTER TABLE alarms ADD COLUMN result TEXT NOT NULL DEFAULT ''")
            if 'weekdays' not in {r[1] for r in c.execute('PRAGMA table_info(alarms)')}:
                c.execute("ALTER TABLE alarms ADD COLUMN weekdays TEXT NOT NULL DEFAULT '[]'")
    @property
    def zone(self):return self.store.config.get('timezone','Europe/Paris')
    def now(self):return dt.datetime.fromtimestamp(self.clock(),ZoneInfo(self.zone))
    def describe(self,stamp):return dt.datetime.fromtimestamp(stamp,ZoneInfo(self.zone)).strftime('%d/%m/%Y à %H:%M')
    def create(self,owner,label,*,seconds=None,hour=None,minute=0,date=None,daily=False,actions=None,weekdays=None):
        if weekdays is not None and (not isinstance(weekdays,list) or any(type(d)!=int or not 0<=d<=6 for d in weekdays)):raise ValueError('Jours : lundi=0, dimanche=6.')
        weekdays=sorted(set(weekdays or []));daily=bool(daily or weekdays)
        actions=validate_actions(actions);zone=self.zone;now=self.clock();label=str(label or 'Réveil').strip()[:500] or 'Réveil'
        if seconds is not None:
            if isinstance(seconds,bool) or not isinstance(seconds,(int,float)) or not math.isfinite(seconds) or not 1<=seconds<=366*86400:raise ValueError('durée de 1 seconde à 366 jours')
            if daily:raise ValueError('une durée relative ne peut pas être quotidienne')
            due=now+seconds;hour=minute=None
        else:
            if type(hour)!=int or type(minute)!=int or not 0<=hour<=23 or not 0<=minute<=59:raise ValueError('heure invalide')
            if date:
                due=local_timestamp(dt.datetime.combine(dt.date.fromisoformat(date),dt.time(hour,minute)),zone)
                if due<=now:raise ValueError('cette date est déjà passée')
                if weekdays and dt.date.fromisoformat(date).weekday() not in weekdays:raise ValueError('La date ne correspond pas aux jours choisis.')
            else:due=next_daily(hour,minute,zone,now,weekdays)
        with self.store.connect() as c:
            if c.execute("SELECT count(*) FROM alarms WHERE status IN ('pending','ringing')").fetchone()[0]>=100:raise ValueError('100 alarmes actives maximum')
            i=c.execute('INSERT INTO alarms(owner,label,due,daily,hour,minute,zone,actions,weekdays) VALUES(?,?,?,?,?,?,?,?,?)',(owner,label,due,int(daily),hour,minute,zone,json.dumps(actions,ensure_ascii=False),json.dumps(weekdays))).lastrowid
        when=self.describe(due)
        if seconds is not None and seconds%60:
            when=dt.datetime.fromtimestamp(due,ZoneInfo(zone)).strftime('%d/%m/%Y à %H:%M:%S')
        return {'id':i,'due':due,'message':f'{label} programmé pour le {when}'+(' (jours sélectionnés).' if weekdays else ' (tous les jours).' if daily else '.')+(f' {len(actions)} actions prévues.' if actions else '')}
    def list(self,owner=None,active=True):
        sql='SELECT id,owner,label,due,daily,hour,minute,zone,status,started,actions,result,weekdays FROM alarms WHERE 1=1';args=[]
        if owner is not None:sql+=' AND owner=?';args.append(owner)
        if active:sql+=" AND status IN ('pending','ringing')"
        with self.store.connect() as c:rows=c.execute(sql+' ORDER BY due DESC LIMIT 100',args).fetchall()
        keys=('id','owner','label','due','daily','hour','minute','zone','status','started','actions','result','weekdays')
        return [{**dict(zip(keys,r)),'actions':json.loads(r[-3]),'weekdays':json.loads(r[-1])} for r in reversed(rows)]
    def cancel(self,owner,alarm_id=None):
        rows=self.list(owner)
        if alarm_id is None and len(rows)!=1:raise ValueError('précise le numéro du réveil (il faut en sélectionner un)')
        i=rows[0]['id'] if alarm_id is None else alarm_id
        with self.store.connect() as c:
            if owner is None:q=c.execute("UPDATE alarms SET status='cancelled' WHERE id=? AND status IN ('pending','ringing')",(i,))
            else:q=c.execute("UPDATE alarms SET status='cancelled' WHERE id=? AND owner=? AND status IN ('pending','ringing')",(i,owner))
            if q.rowcount!=1:raise ValueError('réveil introuvable')
        return 'Réveil annulé.'
    def stop(self,snooze=0):
        if type(snooze)!=int or not 0<=snooze<=120:raise ValueError('report de 1 à 120 minutes')
        now=self.clock()
        with self.store.connect() as c:
            rows=c.execute("SELECT id,daily,hour,minute,zone,weekdays FROM alarms WHERE status='ringing'").fetchall()
            for i,daily,h,m,z,days in rows:
                if snooze:c.execute("UPDATE alarms SET due=?,status='pending',started=NULL WHERE id=?",(now+snooze*60,i))
                elif daily:c.execute("UPDATE alarms SET due=?,status='pending',started=NULL WHERE id=?",(next_daily(h,m,z,now,json.loads(days)),i))
                else:c.execute("UPDATE alarms SET status='done' WHERE id=?",(i,))
        if not rows:return 'Aucun réveil ne sonne.'
        self.state['alarm_active']=False
        return f'Réveil reporté de {snooze} minutes.' if snooze else 'Réveil arrêté.'
    def tick(self):
        now=self.clock()
        # Avoid an unexpected alarm from days ago after a long power outage.
        with self.store.connect() as c:
            if not c.execute("SELECT 1 FROM alarms WHERE status='ringing' OR (status='pending' AND due<=?) LIMIT 1",(now,)).fetchone():
                self.state.update(alarm_active=False,alarm_label='')
                return []
            for i,daily,h,m,z,days in c.execute("SELECT id,daily,hour,minute,zone,weekdays FROM alarms WHERE status='pending' AND due<?",(now-43200,)).fetchall():
                if daily:c.execute("UPDATE alarms SET due=? WHERE id=?",(next_daily(h,m,z,now,json.loads(days)),i))
                else:c.execute("UPDATE alarms SET status='missed' WHERE id=?",(i,))
            c.execute("UPDATE alarms SET status='ringing',started=? WHERE status='pending' AND due<=?",(now,now))
        ringing=[r for r in self.list() if r['status']=='ringing']
        if ringing and all(not r['actions'] and now-(r['started'] or now)>=180 for r in ringing):self.stop();ringing=[]
        self.state['alarm_active']=bool(ringing)
        self.state['alarm_label']=ringing[0]['label'] if ringing else ''
        return ringing
    def act(self,owner,args):
        """Only explicitly supported, validated operations; no shell or arbitrary actions."""
        try:
            action=args.get('action')
            if action=='set_relative':return {'ok':True,**self.create(owner,args.get('label','Minuteur'),seconds=args.get('seconds'),actions=args.get('actions'))}
            if action=='set_absolute' and args.get('date') and not isinstance(args['date'],str):raise ValueError('Date invalide.')
            if action=='set_absolute':return {'ok':True,**self.create(owner,args.get('label','Réveil'),hour=args.get('hour'),minute=args.get('minute',0),date=args.get('date'),daily=args.get('daily') is True,actions=args.get('actions'),weekdays=args.get('weekdays'))}
            if action=='list':return {'ok':True,'message':'; '.join(f"n°{a['id']} : {a['label']}, {self.describe(a['due'])}" for a in self.list(owner)) or 'Aucun réveil programmé.'}
            if action=='cancel':return {'ok':True,'message':self.cancel(owner,args.get('alarm_id'))}
            if action in ('stop','snooze'):return {'ok':True,'message':self.stop(args.get('minutes',5) if action=='snooze' else 0)}
            if action=='clock':return {'ok':True,'message':self.now().strftime('Nous sommes le %d/%m/%Y, il est %H h %M.')}
            raise ValueError('action inconnue')
        except (ValueError,TypeError,OverflowError,KeyError) as e:return {'ok':False,'message':str(e)}
    def is_complex(self,text):
        s=clean(text)
        return bool(re.search(r'\b(dans|demain|alerte|scenario|chaque jour|tous les jours|a [0-9]+|a [a-z]+ heures?)\b',s) and re.search(r'\b(meteo|infos|informations|actualites|blagues?|conneries|radio|musique|raconte|racontant|disant|puis|ensuite)\b',s))
    def simple_scenario(self,text,owner):
        # Bounded offline grammar for common relative, ordered French routines.
        s=clean(text);m=re.search(r'\bdans (.+)',s);schedule={}
        if m:
            val=m[1];duration=re.match(r'(\d+)h(?: ?(\d{1,2}))?(?:\b|$)',val)
            if duration:seconds=int(duration[1])*3600+int(duration[2] or 0)*60;tail=val[duration.end():]
            else:
                seconds=0;tail=val
                while True:
                    unit=re.match(r'^(?:et )?([a-z0-9 ]+?) (heures?|minutes?|secondes?)(?: |$)',tail)
                    if not unit:break
                    try:n=number(unit[1])
                    except ValueError:break
                    seconds+=n*(3600 if unit[2].startswith('heure') else 60 if unit[2].startswith('minute') else 1);tail=tail[unit.end():]
                extra=re.match(r'^(?:et )?(demie?|quart|\d+)(?: |$)',tail)
                if extra and seconds>=3600:
                    seconds+=number(extra[1])*60;tail=tail[extra.end():]
            if not seconds:return None
            schedule={'action':'set_relative','seconds':seconds}
        else:
            m=re.search(r'\ba (\d{1,2})h(\d{1,2})?\b',s)
            if m:
                h=int(m[1]);minute=int(m[2] or 0);tail=s[m.end():]
            else:
                m=re.search(r'\ba ([a-z0-9 ]+?) heures?(?: |$)',s)
                if not m:return None
                try:h=number(m[1])
                except ValueError:return None
                minute=0;tail=s[m.end():]
                # Explicit minute digits, or spoken quarter/half; complex values go to Gemini.
                extra=re.match(r'^(?:et )?(\d{1,2}|demie?|quart)(?: |$)',tail)
                if extra:minute=number(extra[1]);tail=tail[extra.end():]
            # Exact dates with spoken month/day are interpreted by Gemini, never guessed.
            if re.search(r'\b(?:janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre|lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)\b',s):return None
            if 'ce soir' in s and 1<=h<12:h+=12
            date=(self.now().date()+dt.timedelta(days=1)).isoformat() if 'demain' in s else self.now().date().isoformat() if ('ce soir' in s or 'aujourd hui' in s) else None
            schedule={'action':'set_absolute','hour':h,'minute':minute,'date':date,'daily':'tous les jours' in s or 'chaque jour' in s}
        # Only accept a fully recognized sequence, otherwise ask the Live model.
        actions=[]; patterns=[('weather',r'\b(?:la )?meteo\b'),('news',r'\b(?:les )?(?:infos|actualites|informations)\b'),('joke',r'\b(?:des |une )?(?:blagues?|conneries)\b'),('music',r'\b(?:la )?radio(?: (.+?))?(?= (?:puis|ensuite|et) |$)'),('music',r'\b(?:de la |la )?musique\b')]
        hits=[]
        for kind,pattern in patterns:
            for match in re.finditer(pattern,tail):
                t=match[1].strip() if kind=='music' and match.lastindex and match[1] else ''
                if kind=='weather':
                    city=re.match(r' (?:a|pour) (.+?)(?= (?:puis|ensuite|et) |$)',tail[match.end():]);t=city[1] if city else ''
                    end=match.end()+len(city[0]) if city else match.end()
                else:end=match.end()
                hits.append((match.start(),end,{'kind':kind,'text':t}))
        if not hits:return None
        # Reject unrecognized content rather than silently dropping a requested step.
        remaining=tail
        for start,end,a in sorted(hits,reverse=True):remaining=remaining[:start]+' '+remaining[end:]
        remaining=re.sub(r'\b(?:tu|me|moi|fais|fait|faire|une|un|alerte|reveil|rappel|en|disant|dit|dis|racontant|raconte|mettant|mets|met|jouant|joue|lancant|lance|de|la|le|les|des|du|puis|ensuite|et|avec|s|il|te|plait|merci|demain|aujourd|hui|ce|soir|tous|jours|chaque)\b','',remaining)
        if remaining.strip():return None
        actions=[a for _,_,a in sorted(hits,key=lambda x:x[0])]
        return self.act(owner,{**schedule,'label':'Scénario','actions':actions})
    def voice(self,text,owner):
        s=clean(re.sub(r'\b(\d{1,2})\s*:\s*(\d{2})\b',r'\1h\2',text))
        if re.search(r'\b(?:pourquoi|comment|combien|quand|exemple|que se passe|est ce que mon)\b',s):
            return None
        if re.search(r'\b(?:jours ouvres|jours ouvrables|du lundi au vendredi|tous les lundis|chaque lundi|week end|les week ends|tous les samedis|tous les dimanches)\b',s):return None # Gemini interprets recurrence; do not program the wrong date offline.
        if re.search(r'\b(?:pas|jamais|aucun|aucune)\b',s.split('rappelle moi de ')[0]) and re.search(r'\b(?:reveil|reveille|alarme|minuteur|chrono|rappelle|rappel|alerte)\b',s):
            return {'ok':False,'message':'Je ne modifie aucune alarme.'}
        if self.is_complex(text):
            if CALENDAR.search(s):return None
            return self.simple_scenario(text,owner)
        if re.search(r'\b(?:arrete|stop|coupe|eteins) (?:le |la |mon )?(?:reveil|alarme|sonnerie)\b',s):return self.act(owner,{'action':'stop'})
        if re.search(r'\b(?:encore|reporte|repete|rappelle)\b',s) and self.state.get('alarm_active'):
            m=re.search(r'(?:dans |encore )([a-z0-9 ]+?) minutes?',s)
            try:return self.act(owner,{'action':'snooze','minutes':number(m[1]) if m else 5})
            except ValueError:return {'ok':False,'message':'Je n’ai pas compris la durée.'}
        if re.fullmatch(r'(?:(?:wesh |bonjour |salut )?manu )?(?:quelle heure|quel jour|quelle date)(?: est il| est on| sommes nous| est ce)?(?: s il te plait)?',s):return self.act(owner,{'action':'clock'})
        if re.search(r'\b(?:liste|quels|mes) (?:les |des )?(?:reveils|alarmes|minuteurs|rappels)\b',s):return self.act(owner,{'action':'list'})
        if re.search(r'\b(?:annule|supprime) (?:le |mon |un )?(?:reveil|alarme|minuteur|rappel)\b',s):
            m=re.search(r'(?:numero|n) (\d+)',s);return self.act(owner,{'action':'cancel','alarm_id':int(m[1]) if m else None})
        if not re.search(r'\b(?:reveil|reveille|alarme|minuteur|chrono|chronometre|rappelle|rappel|alerte)\b',s):return None
        title='Minuteur' if any(x in s for x in ('minuteur','chrono')) else 'Rappel' if re.search(r'\brapp(?:el|elle)\b',s) else 'Réveil'
        try:
            anchors=list(re.finditer(r'\bdans ',s))
            m=anchors[-1] if anchors else re.search(r'\b(?:minuteur|chrono|chronometre) (?:de|d|pour) ',s)
            if m:
                total,tail=duration(s[m.end():])
                if not total or re.match(r'^(?:et|puis|\d+)\b',tail):return None
                if title=='Rappel':title=reminder_label(s,m.start(),tail)
                elif tail not in ('','merci','s il te plait'):return None
                return self.act(owner,{'action':'set_relative','seconds':total,'label':title})
            # Find the time, not the preposition in e.g. « téléphoner à Paul ».
            for m in reversed(list(re.finditer(r'\ba ',s))):
                clock=s[m.end():]
                parts=re.split(r' (?:demain|tous les jours|chaque jour|ce soir|aujourd hui|du matin|du soir|pour me dire|pour me rappeler|de|d|que je dois)\b',clock,maxsplit=1)
                val=parts[0].strip()
                short=re.fullmatch(r'(\d{1,2})h(\d{1,2})?',val)
                t=short or re.fullmatch(r'(.+?) (?:heures?|h)(?: (.+))?',val)
                htext=t[1] if t else val
                mitext=t[2] if t else None
                try:
                    h=12 if htext=='midi' else 0 if htext=='minuit' else number(htext)
                    mi=number(mitext.removeprefix('et ')) if mitext else 0
                except ValueError:continue
                if ('ce soir' in s or 'du soir' in s) and 1<=h<12:h+=12
                date=calendar_date(s,self.now().date())
                if CALENDAR.search(s) and not date:return None
                if title=='Rappel':
                    tail=re.sub(r'^(?:demain|aujourd hui|ce soir)\b','',clock[len(val):].strip()).strip()
                    title=reminder_label(s,m.start(),tail)
                return self.act(owner,{'action':'set_absolute','hour':h,'minute':mi,'date':date.isoformat() if date else None,'daily':'tous les jours' in s or 'chaque jour' in s,'label':title})
        except ValueError:
            return {'ok':False,'message':'Vérifie la date, l’heure ou la durée demandée.'}
        if self.store.config.get('keys'):return None
        return {'ok':False,'message':'Précise une heure, par exemple demain à sept heures, ou une durée, par exemple dans dix minutes.'}

    def recover(self):
        """An interrupted execution is recorded, not silently repeated after a restart."""
        now=self.clock()
        with self.store.connect() as c:
            for i,daily,h,m,z,days in c.execute("SELECT id,daily,hour,minute,zone,weekdays FROM alarms WHERE status='ringing' AND actions!='[]'").fetchall():
                if daily:c.execute("UPDATE alarms SET status='pending',due=?,started=NULL,result='Interrompu par redémarrage' WHERE id=?",(next_daily(h,m,z,now,json.loads(days)),i))
                else:c.execute("UPDATE alarms SET status='interrupted',result='Interrompu par redémarrage' WHERE id=?",(i,))
    def running(self, row):
        with self.store.connect() as c:
            return c.execute("SELECT 1 FROM alarms WHERE id=? AND status='ringing' AND started=?",(row['id'],row['started'])).fetchone() is not None
    def finish(self,row,result):
        with self.store.connect() as c:
            if row['daily']:
                c.execute("UPDATE alarms SET status='pending',started=NULL,due=?,result=? WHERE id=? AND status='ringing' AND started=?",(next_daily(row['hour'],row['minute'],row['zone'],self.clock(),row['weekdays']),result,row['id'],row['started']))
            else:
                c.execute("UPDATE alarms SET status='done',result=? WHERE id=? AND status='ringing' AND started=?",(result,row['id'],row['started']))
        self.tick()
    async def execute(self,row,runner):
        outcomes=[];self.state['scenario_active']=True;self.state['alarm_audio']=True
        try:
            for i,a in enumerate(row['actions']):
                if not self.running(row):break
                self.state['message']=f"{row['label']} : {i+1}/{len(row['actions'])}"
                task=asyncio.create_task(runner.step(row['owner'],a,self.beep))
                try:
                    while not task.done():
                        await asyncio.wait({task},timeout=.25)
                        if not self.running(row):task.cancel();break
                    try:ok=await task
                    except asyncio.CancelledError:
                        if not self.running(row):break
                        raise
                    except Exception:ok=False;log.warning('Action du scénario échouée')
                    outcomes.append(f"{a['kind']}: {'OK' if ok else 'échec'}")
                finally:
                    if not task.done():task.cancel();await asyncio.gather(task,return_exceptions=True)
            if self.running(row):self.finish(row,' ; '.join(outcomes))
            else:await runner.local.music.stop()
        finally:self.state['scenario_active']=False;self.state['alarm_audio']=False
    async def run(self,runner=None):
        announced=set()
        self.recover()
        while True:
            try:
                ringing=self.tick()
                announced.intersection_update(r['id'] for r in ringing)
                if ringing:
                    # Let a live audio session release its player before sounding the alarm.
                    await asyncio.sleep(.35)
                    if self.state.get('alarm_active') and not self.state.get('audio_test_active'):
                        scenario=next((r for r in ringing if r['actions']),None)
                        if scenario and runner:
                            await self.execute(scenario,runner);continue
                        self.state['alarm_audio']=True
                        try:
                            await self.beep()
                            for r in ringing:
                                if r['id'] not in announced and self.state.get('alarm_active'):
                                    announced.add(r['id']);await self.announce(r['label'])
                        finally:self.state['alarm_audio']=False
                    await asyncio.sleep(2.4)
                else:await asyncio.sleep(.5)
            except asyncio.CancelledError:raise
            except Exception:log.warning('Erreur ordonnanceur réveils');self.state['alarm_audio']=False;await asyncio.sleep(2)
    async def beep(self):
        c=self.store.config;v=c.get('alarm_volume',75)
        pcm=array('h',(int(12000*math.sin(2*math.pi*(660 if i<9600 else 880)*i/24000)*min(1,i/300,(19200-i)/300)) for i in range(19200)))
        raw=output_audio(pcm.tobytes(),{'volume':v})
        p=await asyncio.create_subprocess_exec('aplay','-q','-D',c['speaker'],'-t','raw','-f','S16_LE','-c','1','-r','24000',stdin=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
        try:await asyncio.wait_for(p.communicate(raw),4)
        finally:
            if p.returncode is None:p.kill();await p.wait()

    async def announce(self,label):
        from .local import Local
        local=Local(self.store,self.state)
        return await local.say("C’est l’heure, "+label,volume=self.store.config.get('alarm_volume',75))

ALARM_TOOL={'name':'manu_alarm','description':'Créer, lister, annuler, arrêter ou reporter un réveil, minuteur, rappel ou scénario local (actions ordonnées à une date/heure ou après un délai); donner la date et l’heure du robot. Appeler avant d’affirmer une action réussie. Demander des précisions si ambigu.','parameters':{'type':'OBJECT','properties':{'action':{'type':'STRING','enum':['set_relative','set_absolute','list','cancel','stop','snooze','clock']},'seconds':{'type':'INTEGER','description':'Délai total en secondes'},'hour':{'type':'INTEGER','description':'Heure locale 0–23'},'minute':{'type':'INTEGER'},'date':{'type':'STRING','description':'Date ISO AAAA-MM-JJ si demandée; sinon prochaine occurrence'},'daily':{'type':'BOOLEAN'},'weekdays':{'type':'ARRAY','description':'Jours de répétition : lundi=0, mardi=1, mercredi=2, jeudi=3, vendredi=4, samedi=5, dimanche=6. Pour les jours ouvrés : 0 à 4.','items':{'type':'INTEGER'}},'label':{'type':'STRING','description':'Libellé du rappel'},'actions':{'type':'ARRAY','description':'Actions ordonnées à exécuter au déclenchement; si une demande contient plusieurs actions, inclure toutes dans l’ordre exact. Pas de sonnerie sauf si demandée. La météo et les actualités seront recherchées au moment prévu. Musique sans durée continue jusqu’à la prochaine action audio.','items':{'type':'OBJECT','properties':{'kind':{'type':'STRING','enum':['beep','say','joke','weather','news','ask','music','stop_music','wait']},'text':{'type':'STRING','description':'Texte à dire, lieu météo, thème, consigne IA ou nom de musique/radio'},'seconds':{'type':'INTEGER','description':'Durée de pause ou de musique en secondes, 0 pour musique continue'}},'required':['kind'] }},'alarm_id':{'type':'INTEGER'},'minutes':{'type':'INTEGER','description':'Durée du report'}},'required':['action']}}

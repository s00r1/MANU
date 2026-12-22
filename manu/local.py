"""Local French speech recognition, opt-in speaker enrollment and media."""
import asyncio, json, math, re, unicodedata, contextlib, logging, time, io, wave
from collections import deque
from pathlib import Path
from urllib.parse import urlsplit
from .tempo import Tempo
from . import languages
from .audio import normalize_audio, output_audio, jack_clip
from .alarms import Alarms
from .face import expression
from . import world, priority, vocabulary, youtube
from .radio import RAP_FR, RTL, OLD_RTL, listen, STATIONS, FRENCH, BACKUP, COMMANDS, Channel, control, station_query
from .endpoint import split_cue, load_model, Endpoint
from .voice import phrases, cached_audio
log=logging.getLogger('manu')
MEDIA_TOOL={'name':'manu_media','description':'Lance un titre sur YouTube, un fichier local ou une radio. Pour écouter une chanson précise sur YouTube, utilise action play, source youtube et query avec le titre, l’artiste et la version si précisée, sans URL ni filtre radio. Pour une radio ou un fichier, omets source. list ne couvre que les favoris. Pour toute radio utilise play avec les filtres demandés, sans inventer de lien et sans limiter le choix aux favoris. Utilise query pour un fichier ou un favori. Appelle avant de confirmer. Pour une programmation future, utilise plutôt manu_alarm.','parameters':{'type':'OBJECT','properties':{'action':{'type':'STRING','enum':['list','play','stop','status']},'query':{'type':'STRING'},'source':{'type':'STRING','enum':['youtube','radio','local']}},'required':['action']}}

def normalize(text):
    s=unicodedata.normalize('NFKD',text.casefold())
    return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in s if not unicodedata.combining(c))))

def matches(text, phrase):
    p=normalize(phrase)
    return bool(p) and (' '+p+' ') in (' '+normalize(text)+' ')

def wake_request(text,phrase,name='Manu'):
    """Keep the command spoken after the wake phrase, not the wake phrase itself."""
    value=vocabulary.plain(text)
    for key in (vocabulary.plain(phrase),'salut '+vocabulary.plain(name),vocabulary.plain(name)):
        if key and (value==key or value.startswith(key+' ')):
            return value[len(key):].strip()
    return value

def cosine(a,b):
    if not a or len(a)!=len(b):return -1
    den=math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))
    return sum(x*y for x,y in zip(a,b))/den if den else -1

def speaker_scores(profiles,vector):
    # Compare against a normalized voice centroid. A single lucky match with
    # one training phrase should not decide who gets a private conversation.
    if not vector:return []
    scores=[]
    for name,p in profiles.items():
        if name=='invité' or not p.get('voice_consent'):continue
        samples=[]
        for x in p.get('voiceprints') or ():
            if not isinstance(x,list) or len(x)!=len(vector):continue
            if not all(isinstance(v,(int,float)) and math.isfinite(v) for v in x):continue
            norm=math.sqrt(sum(v*v for v in x))
            if norm:samples.append([v/norm for v in x])
        if samples:
            center=[sum(values) for values in zip(*samples)]
            scores.append((cosine(vector,center),name))
    return sorted(scores,reverse=True)


def identify(profiles, vector, threshold=.72, margin=.10):
    scores=speaker_scores(profiles,vector)
    if not scores or scores[0][0]<threshold or (len(scores)>1 and scores[0][0]-scores[1][0]<margin):return 'invité'
    return scores[0][1]


def wake_match(text,phrase,name='Manu'):
    heard=' '+vocabulary.plain(text)+' '
    for key in priority.wake_phrases(phrase,name):
        command=vocabulary.plain(key)
        # A bare name is a convenience for a standalone call. In a long
        # sentence the restricted decoder can mistake arbitrary words for it.
        if command==vocabulary.plain(name) and command!=vocabulary.plain(phrase):
            if heard.strip()==command:return key
        elif ' '+command+' ' in heard:
            before=heard.partition(' '+command+' ')[0].split()
            if vocabulary.plain(name) not in before:return key
    return None


MEDIA_TOOL['parameters']['properties'].update({
    key:{'type':'STRING','description':description} for key,description in world.FIELDS.items()
})

class Speech:
    def __init__(self, path):
        from vosk import Model, SpkModel, KaldiRecognizer, SetLogLevel
        SetLogLevel(-1); self.model=load_model(Model,Path(path)/'vosk-model-small-fr-0.22');self.spk=SpkModel(str(Path(path)/'vosk-model-spk-0.4')); self.cls=KaldiRecognizer
    def recognizer(self):
        r=self.cls(self.model,16000);r.SetSpkModel(self.spk);return r
    def sleep_recognizer(self,phrase):
        # Reuse the direct-mode recognizer. Final Gemini input transcripts
        # can arrive together with the first sound of the answer.
        grammar=[phrase,'[unk]','réponds','réponse','qui répond','il répond',
                 'personne ne répond','parle','tu réponds','question','dis',
                 'quoi','pardon','japon','bonjour','répète']
        engine=self.cls(self.model,16000,json.dumps(grammar,ensure_ascii=False))
        engine.SetWords(True)
        return engine
    def radio_recognizer(self,wake,stop_phrase=priority.DEFAULT,name='Manu'):
        return vocabulary.decoder(self,[*priority.wake_phrases(wake,name),
                                        *priority.stop_phrases(stop_phrase,name)],COMMANDS)
    def wake_recognizer(self,wake='wesh manu',name='Manu',stop=priority.DEFAULT,previous=''):
        # Give the decoder ordinary speech and the former name as competing
        # hypotheses. Only wake_match may activate a conversation.
        background=['bonjour je','salut je','je veux','je voudrais','bonjour à tous',
                    'oui','non','merci','ça va','je vais','salut ça va','tu peux']
        if previous and (old:=vocabulary.spoken(self.model,previous)):
            background.append(old)
        r=vocabulary.decoder(self,[*priority.wake_phrases(wake,name),*priority.stop_phrases(stop,name)],background)
        r.SetSpkModel(self.spk)
        return r

    @staticmethod
    def feed(r,chunk):
        if r.AcceptWaveform(chunk):return json.loads(r.Result())
        return None

async def open_mic(c):
    return await asyncio.create_subprocess_exec('arecord','-q','-D',c['mic'],'-t','raw','-f','S16_LE','-c','1','-r','16000','--buffer-time=400000','--period-time=50000',limit=524288,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)

async def terminate(p):
    if p:
        if p.returncode is None:
            with contextlib.suppress(ProcessLookupError):p.kill()
        # A full stdout pipe can prevent wait() from completing after kill().
        if isinstance(p.stdout,asyncio.StreamReader):
            await p.stdout.read()
        await p.wait()

class Music:
    def __init__(self,store):
        self.store=store; self.proc=None;self.current=None;self.channel=None;self.volume_lock=asyncio.Lock();self.tuning=False
        self.offers=[];self.offer_until=0.;self.source=None
        self.youtube_error=''
    @property
    def playing(self):return self.proc is not None and self.proc.returncode is None
    async def stop(self):
        channel=self.channel
        self.proc=self.channel=self.current=self.source=None
        if channel:await channel.close()

    async def change_volume(self,delta,absolute=False):
        async with self.volume_lock:
            if not self.playing:return False
            c=self.store.config
            level=max(0,min(100,delta if absolute else c['music_volume']+delta))
            try:await asyncio.wait_for(self.channel.volume(level),2)
            except (OSError,ValueError,asyncio.TimeoutError):return False
            c['music_volume']=level
            await asyncio.to_thread(self.store.save)
            return True

    async def voice_volume(self,value,absolute=False):
        if type(value) is not int:return {'ok':False}
        async with self.volume_lock:
            c=self.store.config
            old=c['volume']
            c['volume']=max(1,min(100,value if absolute else old+value))
            try:await asyncio.to_thread(self.store.save)
            except OSError:
                c['volume']=old
                return {'ok':False}
            return {'ok':True,'volume':c['volume']}

    async def adjust(self,text):
        event=control(normalize(text))
        if not event:return None
        kind,value=event
        c=self.store.config
        if kind=='stop':
            if not self.playing:return None
            await self.stop()
            return 'stopped'
        if kind in ('voice_step','voice_volume') or (kind in ('step','volume') and not self.playing):
            result=await self.voice_volume(value,kind in ('volume','voice_volume'))
            return 'voice' if result['ok'] else 'failed'
        if kind in ('step','volume'):
            return 'adjusted' if await self.change_volume(value,kind=='volume') else 'failed'
        else:
            changes={kind:value}
            if kind=='register':changes['language']='Français'
            if kind=='language' and value=='Français':changes['register']='Courant'
            c['personality']={**c.get('personality',{}),**changes}
        await asyncio.to_thread(self.store.save)
        return 'adjusted'

    def catalog(self):
        root=self.store.path/'music';root.mkdir(exist_ok=True)
        songs={p.stem:str(p) for p in sorted(root.iterdir()) if p.is_file() and not p.is_symlink() and p.suffix.lower() in {'.mp3','.ogg','.flac','.wav','.m4a','.opus'}}
        for name,url in self.store.config.get('stations',{}).items():
            try:
                u=urlsplit(url)
                if u.scheme in ('https','http') and u.hostname and not u.username and not u.password:songs[name]=url
            except ValueError:pass
        if songs.get('RTL2')==OLD_RTL:songs['RTL2']=RTL
        for name,url in STATIONS.items():songs.setdefault(name,url)
        return songs
    def suggest(self):
        if not self.offers:
            self.offer_until=0.
            return "Je n’arrive pas à ouvrir ces radios. Tu veux essayer quel autre style ou pays ?"
        self.offer_until=time.monotonic()+60
        name=self.offers[0][0]
        return f"Je n’arrive pas à lancer cette radio. Tu veux que j’essaie {name} ?"

    async def followup(self,s):
        if not self.offers or time.monotonic()>self.offer_until:return None
        if s in ('non','non merci','laisse tomber','annule'):
            self.offers.clear()
            return 'declined'
        if s in ('une autre','autre','propose une autre','pas celle la','non une autre'):
            self.offers.pop(0)
            return 'propose'
        if s not in ('oui','ouais','ok','vas y','oui vas y','d accord','lance','lance la','pourquoi pas','oui merci','essaie'):
            return None
        choice=self.offers.pop(0)
        self.offer_until=0.
        self.tuning=True
        try:return 'playing' if await self._attempt([choice]) else 'propose'
        finally:self.tuning=False

    async def play(self,query='',criteria=None):
        self.tuning=True
        try:return await self._play(query,criteria)
        finally:self.tuning=False

    async def _play(self,query,criteria):
        self.offers=[];self.offer_until=0.
        songs=self.catalog()
        q=station_query(normalize(query))
        params=world.filters(criteria or {})
        target=normalize(params.get('name','')) or normalize(q)
        found=[n for n in songs if normalize(n)==target and target]
        if not params and not q:found=[next(iter(songs))]
        if not params and not found:
            params=world.simple_query(q)
            if not params and q:
                found=[n for n in songs if matches(q,n)]
        remote=bool(params and (not found or set(params)!={'name'}))
        french_rap=(params.get('tag') in ('rap','hip hop','hip-hop','french rap','rap francais','rap français')
                    and not params.get('name') and params.get('countrycode','FR')=='FR'
                    and params.get('language','french') in ('french','français','fr')
                    and (params.get('countrycode') or params.get('language') or params.get('tag') not in ('rap','hip hop','hip-hop')))
        if french_rap:
            choices=[(n,songs[n],False) for n in RAP_FR]
        elif remote:
            try:rows=await asyncio.wait_for(asyncio.to_thread(world.search,params),10)
            except asyncio.TimeoutError:rows=[]
            choices=[(n,u,True) for n,u in rows]
        elif found:
            name=found[0]
            choices=[(name,songs[name],False)]
            if name==FRENCH and songs[name]==STATIONS[FRENCH]:choices.append((name,BACKUP,False))
        else:return False
        picks=choices[:3]
        self.offers=choices[3:9]
        if not self.offers:
            fallback=list(RAP_FR) if 'rap' in normalize(str(params)+' '+str(q)) or 'skyrock' in target else ['FIP',FRENCH,'FIP Rock']
            self.offers=[(n,songs[n],False) for n in fallback if n not in [x[0] for x in picks]]
        return await self._attempt(picks)

    async def play_youtube(self,term):
        self.tuning=True
        self.offers.clear()
        self.offer_until=0.
        self.youtube_error=''
        try:
            track=await youtube.resolve(term)
            if 'error' in track:
                self.youtube_error=track['error']
            elif await self._attempt([(track['title'],track['url'],True)],youtube_track=True):
                return True
            else:
                self.youtube_error=youtube.UNAVAILABLE
            return False
        finally:
            self.tuning=False

    async def _attempt(self,choices,*,youtube_track=False):
        if not choices:return False
        await self.stop()
        c=self.store.config
        for name,url,remote in choices:
            if remote:
                try:
                    if not await asyncio.wait_for(asyncio.to_thread(world.public_stream,url),2):continue
                except asyncio.TimeoutError:continue
            channel=Channel()
            try:
                await asyncio.wait_for(channel.start(url,c['speaker'],c.get('music_volume',55),remote=remote),12 if youtube_track else 7)
            except asyncio.CancelledError:
                await channel.close()
                raise
            except (OSError,ValueError,asyncio.TimeoutError):
                await channel.close()
                log.warning('Flux indisponible')
                continue
            self.channel=channel
            self.proc=channel.proc
            self.current=name
            self.source='youtube' if youtube_track else url
            return True
        return False

    async def act(self,args):
        action=args.get('action')
        if action=='list':return {'ok':True,'catalogue':list(self.catalog())[:100]}
        if action=='status':return {'ok':True,'playing':self.playing,'titre':self.current if self.playing else None}
        if action=='stop':await self.stop();return {'ok':True,'message':'Musique arrêtée.'}
        if action=='play':
            if args.get('source')=='youtube':
                ok=await self.play_youtube(args.get('query',''))
                return {'ok':ok,'playing':ok,'titre':self.current if ok else None,
                        'message':'Lecture YouTube démarrée.' if ok else self.youtube_error}
            query=str(args.get('query',''))[:150]
            params=world.filters(args)
            if not params and query and not world.simple_query(normalize(query)) and not any(normalize(n)==normalize(station_query(normalize(query))) for n in self.catalog()):
                params={'name':query}
            ok=await self.play(query,params);return {'ok':ok,'playing':ok,'titre':self.current,'message':'Lecture démarrée.' if ok else self.suggest()}
        return {'ok':False,'message':'Action média inconnue.'}
    async def command(self,text):
        s=normalize(text)
        follow=await self.followup(s)
        if follow:return follow
        if control(s)==('stop',None):await self.stop();return 'stopped'
        if control(s):return await self.adjust(s)
        term=youtube.request(text)
        if term is not None:
            return 'playing' if await self.play_youtube(term) else 'youtube_error'
        if re.search(r'\b(dans|demain|reveil|minuteur|alarme|heure|heures|minutes)\b',s):return None
        s=re.sub(r'^(?:je voudrais|je veux|peux tu|tu peux) (?:ecouter |mettre )?','',s)
        s=re.sub(r'^(?:met|mettre|mais|mes) ','mets ',s)
        if re.match(r'^(?:(?:mets|lance|joue) (?:moi )?)?(?:de la |la |une )?(?:radio|musique|chansons?)\b',s):
            query=re.sub(r'^(?:mets|lance|joue) (?:moi )?','',s)
            if station_query(query)==FRENCH:return 'playing' if await self.play(FRENCH) else 'missing'
        if re.fullmatch(r'(?:(?:mets|joue|lance) (?:moi )?)?(?:(?:une |la )?radio )?(?:de |du |de la )?(?:rap|rappe|rat|hip hop) (?:francais|francaise|fr)(?: a ton choix)?',s):
            return 'playing' if await self.play('rap francais') else 'propose'
        m=re.match(r'^(?:manu )?(?:joue|mets|lance|jouer) (?:moi )?(?:(?:de la|la|une) )?(?:musique|radio)(?: (.*))?$',s)
        if m:
            query=m.group(1) or ''
            if await self.play(query):return 'playing'
            return 'propose' if self.offers else 'missing'
        for prefix in ('joue ', 'mets ', 'lance '):
            if s.startswith(prefix):
                q=s[len(prefix):].removeprefix('moi ')
                if any(normalize(n)==q for n in self.catalog()):return 'playing' if await self.play(q) else 'missing'
        return None

def local_answer(text,name='Manu'):
    value=normalize(text)
    if value in ('bonjour','salut','coucou','bonjour '+normalize(name),'salut '+normalize(name)):return phrases['hello']
    if value in ('qui es tu','comment tu t appelles','comment tu t appelles '+normalize(name)):return f'Je m’appelle {name}.'
    if value in ('merci','au revoir','a bientot'):return phrases['bye']
    return phrases['offline']


def wants_enrollment(text):
    """Match requests for my own voice, not introductions, questions or refusals."""
    s=normalize(text)
    if re.search(r'\b(?:non|ne|pas|jamais|sans|annule|arrete|supprime|efface)\b',s):
        return False
    s=re.sub(r'^(?:s il te plait |est ce que |tu (?:peux|pourrais) |(?:peux|pourrais) tu |'
             r'je (?:veux|voudrais|souhaite) (?:que tu )?|j aimerais (?:que tu )?)+','',s)
    s=re.sub(r' (?:s il te plait|merci)$','',s)
    # Vosk sometimes drops the first syllable of "crée-moi". Require the
    # speaker-recognition purpose to avoid triggering on mentions of profiles.
    if re.fullmatch(r'moi un profil(?: vocal)? (?:afin|pour) .*\breconna\w+.*',s):return True
    verb=r'(?:me |m )?(?:cree|creer|crees|creez|cre|fais|faire|fait|ouvres?|ouvrir|enregistre[rs]?|ajoute[rs]?)(?: moi)?'
    profile=verb+r' (?:un|mon|un nouveau) profil(?:e)?(?: vocal| vocale)?(?: pour moi)?'
    voice=(r'(?:me |m )?(?:apprends?|apprendre|apprennes|enregistre[rs]?|memorise[rs]?)'
           r' (?:ma voix|a me reconnaitre|a reconnaitre ma voix)')
    reason=r'(?: (?:afin (?:de |que )?|pour |comme ca |histoire de ).*\b(?:reconna\w+|identifi\w+|distingu\w+|voix)\b.*)?'
    return bool(re.fullmatch('(?:'+profile+'|'+voice+')'+reason,s))


class Local:
    def __init__(self,store,state):self.store=store;self.state=state;self.speech=state.get('speech_engine');self.music=state.get('music') or Music(store);self.alarms=Alarms(store,state);self.local_until=0.;self.local_profile='invité'
    async def say(self,text,volume=None):
        c=self.store.config;self.state['message']=text
        try:
            self.state['face']='think'
            from .scenarios import Runner
            profile=self.local_profile
            voice=c['profiles'].get(profile,{}).get('voice') or c['voice']
            bank=(phrases['puck1'],phrases['puck2'],phrases['puck3'])
            raw=cached_audio(text) if voice=='Puck' and text in bank else None
            if raw is None:
                if not c.get('keys') or text==phrases['lost']:
                    self.state['face']='error'
                    return False
                ok=await Runner(self.store,self.state,self).cloud(
                    profile,'say',text,volume=c.get('volume',70) if volume is None else volume)
                if not ok:self.state['face']='error'
                return ok
            with wave.open(io.BytesIO(raw),'rb') as w:rate=w.getframerate();pcm=output_audio(w.readframes(w.getnframes()),c if volume is None else {**c,'volume':volume})
            pcm=Tempo(c,profile,rate).feed(pcm,final=True)
            pcm=jack_clip(pcm,rate,c['volume'] if volume is None else volume)
            env=self.state.get('voice_envelope')
            q=await asyncio.create_subprocess_exec('aplay','-q','-D',c['speaker'],'-t','raw','-f','S16_LE','-c','1','-r',str(rate),stdin=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
            try:
                self.state['speech_player']=q
                self.state['face']='talk'
                if env:env.clear();env.push(pcm,rate)
                await asyncio.wait_for(q.communicate(pcm),45)
                return q.returncode==0
            finally:
                await terminate(q)
                if self.state.get('speech_player') is q:self.state.pop('speech_player',None)
        except asyncio.CancelledError:raise
        except Exception:log.warning('Synthèse vocale locale indisponible');return False
        finally:
            if self.state.get('voice_envelope'):self.state['voice_envelope'].clear()
            if self.state.get('face')=='talk':self.state['face']='idle'
    async def wait(self):
        c=self.store.config
        if self.speech is None:
            self.speech=await asyncio.to_thread(Speech,self.store.path/'models');self.state['speech_engine']=self.speech
        from .enrollment import enroll, voice_vector, ask
        from .turns import note_speaker
        r=self.speech.recognizer();mic=None
        detector=None
        recent=deque(maxlen=100)
        radio=None;radio_pcm=bytearray();armed_until=0.
        focused=False
        wake_gate=Endpoint()
        if isinstance(self.speech,Speech):
            detector=self.speech.wake_recognizer(c['wake_phrase'],c['name'],c['stop_phrase'],c.get('previous_name',''))
        # Guided enrolment and manual K3 work without a wake-word.
        async def manual():
            self.state.pop('pending_prompt',None)
            await self.music.stop()
            if c.get('keys'):
                self.state['greet_on_connect']=True
                return 'invité'
            sample=await ask(self,phrases['manual'])
            if not sample:return None
            profile=identify(c['profiles'],voice_vector(sample),c['speaker_threshold'],c.get('speaker_margin',.10))
            if c.get('auto_enroll',True) and wants_enrollment(sample.get('text','')):
                enrolled=await enroll(self,sample)
                if enrolled!='invité':note_speaker(self.state,c,sample,enrolled)
                return None
            request=sample.get('text','').strip()
            request=split_cue(request)[0]
            if request:self.state['pending_prompt']=request
            return profile
        try:
            while True:
                if c.get('enroll_profile'):
                    await terminate(mic);mic=None;was_manual=self.state.pop('manual_wake',False)
                    profile=await enroll(self,target=c['enroll_profile']);r.Reset()
                    if profile!='invité':note_speaker(self.state,c,{},profile)
                    if was_manual:return profile
                    continue
                if self.state.pop('manual_wake',False):
                    self.state['manual_active']=True
                    try:
                        await terminate(mic)
                        mic=None
                        profile=await manual()
                    finally:
                        self.state['manual_active']=False
                    if profile is not None:return profile
                    r.Reset();continue
                if mic is None:mic=await open_mic(c)
                if not self.state.get('scenario_active'):self.state['face']='listen' if armed_until and self.music.playing and not self.state.get('muted') else 'muted' if self.state.get('muted') else 'enroll' if c.get('enroll_profile') else 'music' if self.music.playing else 'listen' if time.monotonic()<self.local_until else 'sleep'
                if self.state.get('alarm_active') and self.music.playing and not self.state.get('scenario_active'):await self.music.stop()
                if self.state.get('muted'):
                    await terminate(mic);mic=None;r.Reset()
                    while self.state.get('muted'):await asyncio.sleep(.2)
                    mic=await open_mic(c);continue
                chunk=await asyncio.wait_for(mic.stdout.readexactly(3200),5)
                if self.state.get('muted') or self.state.get('alarm_audio'):
                    r.Reset()
                    if detector:detector.Reset()
                    recent.clear();wake_gate.reset()
                    continue
                if self.music.source=='youtube' and not self.music.playing:
                    # A finite song ends normally. Never turn its EOF into a radio retry.
                    await self.music.stop()
                    self.local_until=0.
                    self.state['face']='sleep'
                if (self.music.current and not self.music.playing and
                        str(self.music.source).startswith(('http://','https://')) and
                        not self.state.get('scenario_active') and not self.state.get('alarm_active')):
                    await self.music.stop()
                    if c.get('keys'):
                        self.state['pending_prompt']='Le flux radio vient de se couper. Pose cette question sans lancer de lecture. '+self.music.suggest()
                        return 'invité'
                if self.music.playing and not self.state.get('alarm_active') and isinstance(self.speech,Speech):
                    if radio is None:
                        radio=await asyncio.to_thread(self.speech.radio_recognizer,c['wake_phrase'],c['stop_phrase'],c['name'])
                    radio_pcm.extend(normalize_audio(chunk,c))
                    if len(radio_pcm)<9600:continue
                    channel=self.music.channel
                    try:
                        if armed_until and time.monotonic()>=armed_until:
                            armed_until=0.
                            radio.Reset()
                            await asyncio.wait_for(channel.volume(c['music_volume']),2)
                        words=await asyncio.to_thread(listen,radio,bytes(radio_pcm),bool(armed_until),c['wake_phrase'],c['stop_phrase'],c['name'])
                        radio_pcm.clear()
                        if not words:continue
                        if words=='priority_stop':
                            if self.state.get('request_stop'):self.state['request_stop']()
                            else:await self.music.stop()
                            continue
                        if words=='manu':
                            armed_until=time.monotonic()+7
                            await asyncio.wait_for(channel.volume(min(9,c['music_volume'])),2)
                            continue
                        action=await self.music.adjust(words)
                        self.state['message']=action
                        if armed_until and self.music.playing:
                            await asyncio.wait_for(channel.volume(c['music_volume']),2)
                        armed_until=0.
                    except (OSError,ValueError,asyncio.TimeoutError):
                        log.warning('Canal radio indisponible')
                    continue
                if radio is not None:
                    radio=None;armed_until=0.;radio_pcm.clear();r.Reset()
                idle=bool(detector and not self.state.get('alarm_active') and
                          not self.music.playing and time.monotonic()>=self.local_until)
                if focused!=idle:
                    focused=idle
                    recent.clear();wake_gate.reset()
                    r.Reset()
                    if detector:detector.Reset()
                pcm=normalize_audio(chunk,c)
                if idle:
                    recent.append(pcm)
                    pcm=wake_gate.accept(pcm)
                    if not pcm:continue
                result=await asyncio.to_thread(self.speech.feed,detector if idle else r,pcm)
                if result is None:
                    if idle and wake_gate.quiet>=22:
                        detector.Reset()
                        wake_gate.reset()
                    continue
                text=result.get('text','')
                wake=wake_match(text,c['wake_phrase'],c['name'])
                if idle:
                    # Only replay a possible command, never send grammar placeholders.
                    if wake and priority.matches_stop(text,c['stop_phrase'],c['name']):
                        recent.clear();wake_gate.reset()
                        continue
                    if wake and text.split(wake,1)[-1].strip():
                        def decode_request(audio):
                            r.Reset()
                            r.AcceptWaveform(audio)
                            return json.loads(r.FinalResult())
                        full=await asyncio.to_thread(decode_request,b''.join(recent))
                        key=wake_match(full.get('text',''),c['wake_phrase'],c['name'])
                        if key:
                            result,text,wake=full,full['text'],key
                        else:text=wake
                    elif wake:
                        # Discard leading background noise and partial grammar fragments.
                        text=wake
                    recent.clear();wake_gate.reset()
                    if not wake:continue
                    if wake in text:
                        text=text[text.index(wake):]
                if priority.matches_stop(text,c['stop_phrase'],c['name']):
                    if self.state.get('request_stop'):self.state['request_stop']()
                    continue
                # Remove the hand-off before parsing alarms, music and language.
                # Otherwise it can become part of a reminder read back later.
                if not wake or normalize(text)!=normalize(wake):
                    text=split_cue(text)[0]
                if wake:
                    self.state['face']='think'
                    log.info('Réveil vocal détecté')
                if self.state.get('alarm_active') and re.search(r'\b(?:arrete|stop|coupe|eteins|encore|reporte|repete|rappelle)\b',normalize(text)):
                    response=self.alarms.voice(text,self.local_profile)
                    if response:
                        if not self.state.get('alarm_active'):
                            while self.state.get('alarm_audio'):await asyncio.sleep(.1)
                            await self.say(response['message']);r.Reset()
                        continue
                if wake:
                    self.state.pop('pending_prompt',None)
                    request=wake_request(text,wake,c['name'])
                    adjustment=await self.music.adjust(request) if request and not languages.request(request) else None
                    if adjustment=='voice' and c.get('keys'):
                        self.state['pending_prompt']=f"Volume de voix déjà réglé à {c['volume']} %. Confirme uniquement le niveau obtenu."
                        return 'invité'
                    if adjustment:
                        r.Reset()
                        continue
                    await self.music.stop()
                    self.local_profile=(identify(c['profiles'],voice_vector(result),c['speaker_threshold'],c.get('speaker_margin',.10))
                                        if c.get('speaker_guard',True) else 'invité')
                    note_speaker(self.state,c,result,self.local_profile)
                    request=wake_request(text,wake,c['name'])
                    if not request and not self.state.get('alarm_active'):
                        await terminate(mic)
                        mic=None
                        if c.get('keys'):
                            self.state['greet_on_connect']=True
                            return self.local_profile
                        await self.say(phrases['ready'])
                        self.local_until=time.monotonic()+14
                        continue
                request=wake_request(text,wake,c['name']) if wake else text
                if (wake or time.monotonic()<self.local_until) and c.get('auto_enroll',True) and wants_enrollment(request):
                    await terminate(mic)
                    mic=None
                    enrolled=await enroll(self,result)
                    if enrolled!='invité':
                        note_speaker(self.state,c,result,enrolled)
                        if c.get('keys') and c.get('speaker_guard',True):return enrolled
                    self.local_until=0
                    r.Reset()
                    continue
                if not wake and time.monotonic()<self.local_until and c.get('speaker_guard',True):
                    self.local_profile=identify(c['profiles'],voice_vector(result),c['speaker_threshold'],c.get('speaker_margin',.10))
                if wake or time.monotonic()<self.local_until:
                    if not normalize(request):continue
                    if languages.request(request) and c.get('keys'):
                        self.state['pending_prompt']=request
                        return self.local_profile
                    if await self.music.adjust(request):continue
                    self.state['face']='think'
                    response=self.alarms.voice(text,self.local_profile)
                    if response:
                        await self.music.stop();await self.say(response['message']);r.Reset();self.local_until=time.monotonic()+60;continue
                    if matches(text,c['sleep_phrase']):self.local_until=0;continue
                    for phrase,emotion in [('clin d oeil','wink'),('souris','happy'),('fais les gros yeux','angry'),('fais une tete triste','sad'),('sois surpris','surprise')]:
                        if matches(text,phrase):expression(self.state,emotion);break
                    else:
                        if not c.get('keys') and not self.alarms.is_complex(text):
                            action=await self.music.command(request)
                            if action:
                                if action=='youtube_error':
                                    self.state['message']=self.music.youtube_error
                                    self.state['face']='error'
                                self.local_until=0
                                continue
                            await terminate(mic)
                            mic=None
                            await self.say(local_answer(request,c['name']))
                            self.local_until=0
                            continue
                        if wake or (time.monotonic()<self.local_until and c.get("keys")):
                            if request:self.state['pending_prompt']=request
                            else:self.state.pop('pending_prompt',None)
                            return self.local_profile
                        command=await self.music.command(text)
                        if command:self.state['message']=command
                        continue
                    self.local_until=time.monotonic()+60;continue
                if self.music.playing:await self.music.adjust(text)
        finally:await terminate(mic)

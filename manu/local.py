"""Local French speech recognition, opt-in speaker enrollment and media."""
import asyncio, json, math, re, unicodedata, contextlib, logging, time, io, wave
from collections import deque
from pathlib import Path
from urllib.parse import urlsplit
from .audio import normalize_audio, output_audio, jack_clip
from .alarms import Alarms
from .face import expression
from .radio import RTL, OLD_RTL, listen, STATIONS, FRENCH, BACKUP, COMMANDS, Channel, control, station_query
from .endpoint import split_cue, load_model, Endpoint
from .voice import phrases, cached_audio
log=logging.getLogger('manu')
MEDIA_TOOL={'name':'manu_media','description':'Pilote les fichiers audio locaux et radios configurées. Utilise list pour connaître le catalogue, play pour jouer une station ou un morceau. Appelle avant de confirmer. Pour une programmation future, utilise plutôt manu_alarm.','parameters':{'type':'OBJECT','properties':{'action':{'type':'STRING','enum':['list','play','stop','status']},'query':{'type':'STRING'}},'required':['action']}}

def normalize(text):
    s=unicodedata.normalize('NFKD',text.casefold())
    return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in s if not unicodedata.combining(c))))

def matches(text, phrase):
    p=normalize(phrase)
    return bool(p) and (' '+p+' ') in (' '+normalize(text)+' ')

def wake_request(text,phrase):
    """Keep the command spoken after the wake phrase, not the wake phrase itself."""
    value=normalize(text)
    for key in (normalize(phrase),'salut manu','manu'):
        if key and (value==key or value.startswith(key+' ')):
            return value[len(key):].strip()
    return value

def cosine(a,b):
    if not a or len(a)!=len(b):return -1
    den=math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))
    return sum(x*y for x,y in zip(a,b))/den if den else -1

def identify(profiles, vector, threshold=.72, margin=.10):
    if not vector:return 'invité'
    scores=sorted(((max((cosine(vector,x) for x in p.get('voiceprints',[])),default=-1),n) for n,p in profiles.items() if n!='invité' and p.get('voice_consent')),reverse=True)
    if not scores or scores[0][0]<threshold or (len(scores)>1 and scores[0][0]-scores[1][0]<margin):return 'invité'
    return scores[0][1]

WAKE_WORDS=('wesh manu','salut manu','bonjour manu')

def wake_match(text,phrase):
    options=WAKE_WORDS if normalize(phrase)=='wesh manu' else (phrase,)
    return next((key for key in options if matches(text,key)),None)


class Speech:
    def __init__(self, path):
        from vosk import Model, SpkModel, KaldiRecognizer, SetLogLevel
        SetLogLevel(-1); self.model=load_model(Model,Path(path)/'vosk-model-small-fr-0.22');self.spk=SpkModel(str(Path(path)/'vosk-model-spk-0.4')); self.cls=KaldiRecognizer
    def recognizer(self):
        r=self.cls(self.model,16000);r.SetSpkModel(self.spk);return r
    def sleep_recognizer(self,phrase):
        return self.cls(self.model,16000,json.dumps([phrase,'[unk]'],ensure_ascii=False))
    def radio_recognizer(self,wake):
        return self.cls(self.model,16000,json.dumps([*COMMANDS,*WAKE_WORDS,'manu',wake,'[unk]'],ensure_ascii=False))
    def wake_recognizer(self):
        r=self.cls(self.model,16000,json.dumps([*WAKE_WORDS,'[unk]']))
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
    def __init__(self,store):self.store=store; self.proc=None;self.current=None;self.channel=None
    @property
    def playing(self):return self.proc is not None and self.proc.returncode is None
    async def stop(self):
        channel=self.channel
        self.proc=self.channel=self.current=None
        if channel:await channel.close()

    async def adjust(self,text):
        event=control(normalize(text))
        if not event:return None
        kind,value=event
        c=self.store.config
        if kind=='stop':
            if not self.playing:return None
            await self.stop()
            return 'stopped'
        if kind in ('step','volume'):
            key='music_volume' if self.playing else 'volume'
            level=max(1,min(100,c[key]+value if kind=='step' else value))
            if self.playing:
                try:await asyncio.wait_for(self.channel.volume(level),2)
                except (OSError,ValueError,asyncio.TimeoutError):return 'failed'
            c[key]=level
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
    async def play(self,query=''):
        songs=self.catalog()
        q=station_query(normalize(query))
        found=[n for n in songs if normalize(n)==normalize(q)]
        if not found:found=[n for n in songs if q and (matches(n,q) or matches(q,n))]
        if q and not found:return False
        name=found[0] if found else next(iter(songs))
        urls=[songs[name]]
        if name==FRENCH and urls[0]==STATIONS[FRENCH]:urls.append(BACKUP)
        await self.stop()
        c=self.store.config
        for url in urls:
            channel=Channel()
            try:
                await asyncio.wait_for(channel.start(url,c['speaker'],c.get('music_volume',55)),9)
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
            return True
        return False

    async def act(self,args):
        action=args.get('action')
        if action=='list':return {'ok':True,'catalogue':list(self.catalog())[:100]}
        if action=='status':return {'ok':True,'playing':self.playing,'titre':self.current if self.playing else None}
        if action=='stop':await self.stop();return {'ok':True,'message':'Musique arrêtée.'}
        if action=='play':
            ok=await self.play(str(args.get('query',''))[:150]);return {'ok':ok,'playing':ok,'titre':self.current,'message':'Lecture démarrée.' if ok else 'Média introuvable ou lecture impossible.'}
        return {'ok':False,'message':'Action média inconnue.'}
    async def command(self,text):
        s=normalize(text)
        if control(s)==('stop',None):await self.stop();return 'stopped'
        if control(s):return await self.adjust(s)
        if re.search(r'\b(dans|demain|reveil|minuteur|alarme|heure|heures|minutes)\b',s):return None
        s=re.sub(r'^(?:je voudrais|je veux|peux tu|tu peux) (?:ecouter |mettre )?','',s)
        s=re.sub(r'^(?:met|mettre|mais|mes) ','mets ',s)
        if re.match(r'^(?:(?:mets|lance|joue) (?:moi )?)?(?:de la |la |une )?(?:radio|musique|chansons?)\b',s):
            query=re.sub(r'^(?:mets|lance|joue) (?:moi )?','',s)
            if station_query(query)==FRENCH:return 'playing' if await self.play(FRENCH) else 'missing'
        m=re.match(r'^(?:manu )?(?:joue|mets|lance|jouer) (?:moi )?(?:(?:de la|la|une) )?(?:musique|radio)(?: (.*))?$',s)
        if m:return 'playing' if await self.play(m.group(1) or '') else 'missing'
        for prefix in ('joue ', 'mets ', 'lance '):
            if s.startswith(prefix):
                q=s[len(prefix):].removeprefix('moi ')
                if any(normalize(n)==q for n in self.catalog()):return 'playing' if await self.play(q) else 'missing'
        return None

def local_answer(text):
    value=normalize(text)
    if value in ('bonjour','salut','coucou','bonjour manu','salut manu'):return phrases['hello']
    if value in ('qui es tu','comment tu t appelles','comment tu t appelles manu'):return phrases['who']
    if value in ('merci','au revoir','a bientot'):return phrases['bye']
    return phrases['offline']


def wants_enrollment(text):
    return normalize(text) in ('apprends ma voix','enregistre ma voix','cree mon profil','apprends a me reconnaitre')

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
                ok=await asyncio.wait_for(Runner(self.store,self.state,self).cloud(
                    profile,'say',text,volume=c.get('volume',70) if volume is None else volume),18)
                if not ok:self.state['face']='error'
                return ok
            with wave.open(io.BytesIO(raw),'rb') as w:rate=w.getframerate();pcm=output_audio(w.readframes(w.getnframes()),c if volume is None else {**c,'volume':volume})
            pcm=jack_clip(pcm,rate)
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
        r=self.speech.recognizer();mic=None
        detector=None
        recent=deque(maxlen=100)
        radio=None;radio_pcm=bytearray();armed_until=0.
        focused=False
        wake_gate=Endpoint()
        if normalize(c['wake_phrase'])=='wesh manu' and isinstance(self.speech,Speech):
            detector=self.speech.wake_recognizer()
        # Guided enrolment and manual K2 work without a wake-word.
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
                await enroll(self,sample)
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
                if self.music.playing and not self.state.get('alarm_active') and isinstance(self.speech,Speech):
                    if radio is None:
                        radio=await asyncio.to_thread(self.speech.radio_recognizer,c['wake_phrase'])
                    radio_pcm.extend(normalize_audio(chunk,c))
                    if len(radio_pcm)<9600:continue
                    channel=self.music.channel
                    try:
                        if armed_until and time.monotonic()>=armed_until:
                            armed_until=0.
                            radio.Reset()
                            await asyncio.wait_for(channel.volume(c['music_volume']),2)
                        words=await asyncio.to_thread(listen,radio,bytes(radio_pcm),bool(armed_until),c['wake_phrase'])
                        radio_pcm.clear()
                        if not words:continue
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
                wake=wake_match(text,c['wake_phrase'])
                if idle:
                    # Only replay a possible command, never send grammar placeholders.
                    if wake and '[unk]' in text.split(wake,1)[-1]:
                        def decode_request(audio):
                            r.Reset()
                            r.AcceptWaveform(audio)
                            return json.loads(r.FinalResult())
                        full=await asyncio.to_thread(decode_request,b''.join(recent))
                        key=wake_match(full.get('text',''),c['wake_phrase'])
                        if key:
                            result,text,wake=full,full['text'],key
                        else:text=wake
                    recent.clear();wake_gate.reset()
                    if not wake:continue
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
                    request=wake_request(text,wake)
                    if request and await self.music.adjust(request):
                        r.Reset()
                        continue
                    await self.music.stop()
                    self.local_profile=identify(c['profiles'],voice_vector(result),c['speaker_threshold'],c.get('speaker_margin',.10))
                    request=wake_request(text,wake)
                    if not request and not self.state.get('alarm_active'):
                        await terminate(mic)
                        mic=None
                        if c.get('keys'):
                            self.state['greet_on_connect']=True
                            return self.local_profile
                        await self.say(phrases['ready'])
                        self.local_until=time.monotonic()+14
                        continue
                request=wake_request(text,wake) if wake else text
                if (wake or time.monotonic()<self.local_until) and c.get('auto_enroll',True) and wants_enrollment(request):
                    await terminate(mic)
                    mic=None
                    await enroll(self,result)
                    self.local_until=0
                    r.Reset()
                    continue
                if not wake and time.monotonic()<self.local_until and c.get('speaker_guard',True):
                    self.local_profile=identify(c['profiles'],voice_vector(result),c['speaker_threshold'],c.get('speaker_margin',.10))
                if wake or time.monotonic()<self.local_until:
                    if not normalize(request):continue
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
                            if await self.music.command(request):
                                self.local_until=0
                                continue
                            await terminate(mic)
                            mic=None
                            await self.say(local_answer(request))
                            self.local_until=0
                            continue
                        if wake or (time.monotonic()<self.local_until and self.alarms.is_complex(text)):
                            request=wake_request(text,wake or c['wake_phrase'])
                            request=split_cue(request)[0]
                            if request:self.state['pending_prompt']=request
                            else:self.state.pop('pending_prompt',None)
                            return self.local_profile
                        command=await self.music.command(text)
                        if command:self.state['message']=command
                        continue
                    self.local_until=time.monotonic()+60;continue
                if self.music.playing:await self.music.adjust(text)
        finally:await terminate(mic)

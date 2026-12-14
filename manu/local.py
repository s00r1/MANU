"""Local French speech recognition, opt-in speaker enrollment and media."""
import asyncio, json, math, re, unicodedata, contextlib, logging, time, io, wave
from pathlib import Path
from urllib.parse import urlsplit
from .audio import normalize_audio, output_audio
from .alarms import Alarms
from .face import expression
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

class Speech:
    def __init__(self, path):
        from vosk import Model, SpkModel, KaldiRecognizer, SetLogLevel
        SetLogLevel(-1); self.model=Model(str(Path(path)/'vosk-model-small-fr-0.22'));self.spk=SpkModel(str(Path(path)/'vosk-model-spk-0.4')); self.cls=KaldiRecognizer
    def recognizer(self):
        r=self.cls(self.model,16000);r.SetSpkModel(self.spk);return r
    @staticmethod
    def feed(r,chunk):
        if r.AcceptWaveform(chunk):return json.loads(r.Result())
        return None

async def open_mic(c):
    return await asyncio.create_subprocess_exec('arecord','-q','-D',c['mic'],'-t','raw','-f','S16_LE','-c','1','-r','16000',stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)

async def terminate(p):
    if p:
        if p.returncode is None:
            with contextlib.suppress(ProcessLookupError):p.kill()
        await p.wait()

class Music:
    def __init__(self,store):self.store=store; self.proc=None;self.current=None
    @property
    def playing(self):return self.proc is not None and self.proc.returncode is None
    async def stop(self):await terminate(self.proc);self.proc=None;self.current=None
    def catalog(self):
        root=self.store.path/'music';root.mkdir(exist_ok=True)
        songs={p.stem:str(p) for p in sorted(root.iterdir()) if p.is_file() and not p.is_symlink() and p.suffix.lower() in {'.mp3','.ogg','.flac','.wav','.m4a','.opus'}}
        for name,url in self.store.config.get('stations',{}).items():
            try:
                u=urlsplit(url)
                if u.scheme in ('https','http') and u.hostname and not u.username and not u.password:songs[name]=url
            except ValueError:pass
        return songs
    async def play(self,query=''):
        songs=self.catalog(); q=normalize(query)
        if not songs:return False
        found=[n for n in songs if q and (q in normalize(n) or normalize(n) in q)]
        if q and not found:return False
        name=found[0] if found else next(iter(songs));await self.stop()
        self.proc=await asyncio.create_subprocess_exec('mpv','--no-config','--no-video','--really-quiet','--no-ytdl','--ao=alsa','--audio-device=alsa/'+self.store.config['speaker'],'--volume='+str(self.store.config.get('music_volume',55)),'--',songs[name],stdout=asyncio.subprocess.DEVNULL,stderr=asyncio.subprocess.DEVNULL)
        await asyncio.sleep(.35)
        if self.proc.returncode is not None:self.proc=None;return False
        self.current=name
        return True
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
        if any(matches(s,p) for p in ('arrête la musique','stop musique','coupe la musique')):await self.stop();return 'stopped'
        m=re.match(r'^(?:manu )?(?:joue|mets|lance|jouer) (?:moi )?(?:(?:de la|la|une) )?(?:musique|radio)(?: (.*))?$',s)
        if m:return 'playing' if await self.play(m.group(1) or '') else 'missing'
        for prefix in ('joue ', 'mets ', 'lance '):
            if s.startswith(prefix):
                q=s[len(prefix):].removeprefix('moi ')
                if any(normalize(n)==q for n in self.catalog()):return 'playing' if await self.play(q) else 'missing'
        return None

class Local:
    def __init__(self,store,state):self.store=store;self.state=state;self.speech=state.get('speech_engine');self.music=state.get('music') or Music(store);self.alarms=Alarms(store,state);self.local_until=0.;self.local_profile='invité'
    async def say(self,text,volume=None):
        c=self.store.config;self.state['message']=text
        try:
            p=await asyncio.create_subprocess_exec('espeak-ng','--stdout','-v','fr','-s','155','--stdin',stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
            try:raw,_=await asyncio.wait_for(p.communicate(text.encode()),10)
            finally:await terminate(p)
            with wave.open(io.BytesIO(raw),'rb') as w:rate=w.getframerate();pcm=output_audio(w.readframes(w.getnframes()),c if volume is None else {**c,'volume':volume})
            self.state['face']='talk';env=self.state.get('voice_envelope')
            if env:env.clear();env.push(pcm,rate)
            q=await asyncio.create_subprocess_exec('aplay','-q','-D',c['speaker'],'-t','raw','-f','S16_LE','-c','1','-r',str(rate),stdin=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
            try:
                await asyncio.wait_for(q.communicate(pcm),45)
                return q.returncode==0
            finally:await terminate(q)
        except asyncio.CancelledError:raise
        except Exception:log.warning('Synthèse vocale locale indisponible');return False
        finally:
            if self.state.get('voice_envelope'):self.state['voice_envelope'].clear()
    async def wait(self):
        c=self.store.config
        if self.speech is None:
            self.speech=await asyncio.to_thread(Speech,self.store.path/'models');self.state['speech_engine']=self.speech
        r=self.speech.recognizer();mic=await open_mic(c);samples=[]
        try:
            while True:
                if not self.state.get('scenario_active'):self.state['face']='muted' if self.state.get('muted') else 'enroll' if c.get('enroll_profile') else 'music' if self.music.playing else 'listen' if time.monotonic()<self.local_until else 'sleep'
                if self.state.get('alarm_active') and self.music.playing and not self.state.get('scenario_active'):await self.music.stop()
                if self.state.get('muted'):
                    await terminate(mic);mic=None;r.Reset()
                    while self.state.get('muted'):await asyncio.sleep(.2)
                    mic=await open_mic(c);continue
                chunk=await asyncio.wait_for(mic.stdout.readexactly(3200),5)
                if self.state.get('muted') or self.state.get('alarm_audio'):r.Reset();continue
                result=await asyncio.to_thread(self.speech.feed,r,normalize_audio(chunk,c))
                if not result:continue
                text=result.get('text',''); vector=result.get('spk'); n=c.get('enroll_profile')
                if n:
                    if n not in c['profiles'] or not c['profiles'][n].get('voice_consent'):c['enroll_profile']='';self.store.save();samples.clear();continue
                    if vector and result.get('spk_frames',0)>=80:
                        samples.append(vector); self.state['message']=f'Voix {len(samples)}/3'
                        if len(samples)>=3:
                            c['profiles'][n]['voiceprints']=samples[:];c['enroll_profile']='';self.store.save();samples.clear();self.state['message']='Voix enregistrée'
                    continue
                wake=matches(text,c['wake_phrase']) or matches(text,'salut manu')
                if self.state.get('alarm_active') and re.search(r'\b(?:arrete|stop|coupe|eteins|encore|reporte|repete|rappelle)\b',normalize(text)):
                    response=self.alarms.voice(text,self.local_profile)
                    if response:
                        if not self.state.get('alarm_active'):
                            while self.state.get('alarm_audio'):await asyncio.sleep(.1)
                            await self.say(response['message']);r.Reset()
                        continue
                if wake or (normalize(text).startswith('manu ') and time.monotonic()>=self.local_until):
                    await self.music.stop()
                    self.local_profile=identify(c['profiles'],vector if result.get('spk_frames',0)>=80 else None,c['speaker_threshold'])
                if wake or time.monotonic()<self.local_until or normalize(text).startswith('manu '):
                    response=self.alarms.voice(text,self.local_profile)
                    if response:
                        await self.music.stop();await self.say(response['message']);r.Reset();self.local_until=time.monotonic()+60;continue
                    if matches(text,c['sleep_phrase']) or matches(text,'manu dors'):self.local_until=0;continue
                    for phrase,emotion in [('clin d oeil','wink'),('souris','happy'),('fais les gros yeux','angry'),('fais une tete triste','sad'),('sois surpris','surprise')]:
                        if matches(text,phrase):expression(self.state,emotion);break
                    else:
                        if wake or normalize(text).startswith('manu ') or (time.monotonic()<self.local_until and self.alarms.is_complex(text)):
                            request=wake_request(text,c['wake_phrase'])
                            if request:self.state['pending_prompt']=request
                            else:self.state.pop('pending_prompt',None)
                            return self.local_profile
                        command=await self.music.command(text)
                        if command:self.state['message']=command
                        continue
                    self.local_until=time.monotonic()+60;continue
                if self.music.playing and any(matches(text,p) for p in ('arrête la musique','stop musique','coupe la musique')):await self.music.stop()
        finally:await terminate(mic)

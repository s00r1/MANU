"""Local French speech recognition, opt-in speaker enrollment and media."""
import asyncio, json, math, re, unicodedata, contextlib, logging
from pathlib import Path
from urllib.parse import urlsplit
from .audio import normalize_audio
log=logging.getLogger('manu')

def normalize(text):
    s=unicodedata.normalize('NFKD',text.casefold())
    return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in s if not unicodedata.combining(c))))

def matches(text, phrase):
    p=normalize(phrase)
    return bool(p) and (' '+p+' ') in (' '+normalize(text)+' ')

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
    def __init__(self,store):self.store=store; self.proc=None
    @property
    def playing(self):return self.proc is not None and self.proc.returncode is None
    async def stop(self):await terminate(self.proc);self.proc=None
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
        return True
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
    def __init__(self,store,state):self.store=store;self.state=state;self.speech=None;self.music=Music(store)
    async def wait(self):
        c=self.store.config
        if self.speech is None:self.speech=await asyncio.to_thread(Speech,self.store.path/'models')
        r=self.speech.recognizer();mic=await open_mic(c);samples=[]
        try:
            while True:
                self.state['face']='muted' if self.state.get('muted') else 'enroll' if c.get('enroll_profile') else 'music' if self.music.playing else 'sleep'
                if self.state.get('muted'):
                    await terminate(mic);mic=None;r.Reset()
                    while self.state.get('muted'):await asyncio.sleep(.2)
                    mic=await open_mic(c);continue
                chunk=await mic.stdout.readexactly(3200)
                if self.state.get('muted'):r.Reset();continue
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
                if matches(text,c['wake_phrase']) or matches(text,'salut manu'):
                    await self.music.stop()
                    return identify(c['profiles'],vector if result.get('spk_frames',0)>=80 else None,c['speaker_threshold'])
                if self.music.playing and any(matches(text,p) for p in ('arrête la musique','stop musique','coupe la musique')):await self.music.stop()
        finally:await terminate(mic)

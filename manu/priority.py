"""Local priority phrase detector. One USB capture shared with the conversation."""
import asyncio
import json
import logging
import re
import unicodedata

DEFAULT='Manu stop'


def tokens(text):
    text=unicodedata.normalize('NFC',text.casefold())
    return ' '.join(re.findall(r'[^\W_]+',text))


def validate(phrase,wake):
    if not isinstance(phrase,str) or not isinstance(wake,str):raise ValueError('Phrase invalide.')
    if not tokens(wake):raise ValueError('Choisis une phrase de réveil prononçable.')
    value=tokens(phrase)
    if not value or len(phrase)>60 or len(value.split())>7:
        raise ValueError('Choisis une phrase d’arrêt courte, de 1 à 7 mots.')
    for start in (wake,'wesh manu','salut manu','bonjour manu'):
        if ' '+value+' ' in ' '+tokens(start)+' ':
            raise ValueError('La phrase d’arrêt doit être distincte du réveil.')
    return phrase.strip()


def stop_phrases(phrase):
    value=tokens(phrase or '')
    if value in ('manu stop','stop manu'):
        return ('manu stop','stop manu')
    return (value,) if value else ()


def matches_stop(text,phrase):
    words=' '+tokens(text)+' '
    return any(' '+option+' ' in words for option in stop_phrases(phrase))


def recognizer(speech,phrase):
    grammar=[*stop_phrases(phrase),'[unk]','wesh manu','bonjour manu','salut manu']
    return speech.cls(speech.model,16000,json.dumps(grammar,ensure_ascii=False))


def detected(engine,pcm,phrase):
    complete=engine.AcceptWaveform(pcm)
    data=json.loads(engine.Result() if complete else engine.PartialResult())
    text=data.get('text') or data.get('partial','')
    if len(text)>200:engine.Reset()
    return matches_stop(text,phrase)


class Monitor:
    def __init__(self,mic,engine,phrase,state):
        self.mic=mic
        self.engine=engine
        self.phrase=phrase
        self.state=state
        self.stdout=self
        self.audio=asyncio.Queue(100)
        self.priority=asyncio.Queue(15)
        self.tasks=[asyncio.create_task(self.pump()),asyncio.create_task(self.listen())]

    def discard(self):
        while not self.audio.empty():self.audio.get_nowait()

    async def readexactly(self,n):
        if n!=3200:raise ValueError('Taille de bloc micro incorrecte')
        pcm=await self.audio.get()
        if pcm is None:raise EOFError('Capture audio interrompue')
        return pcm

    async def pump(self):
        try:
            while True:
                block=await asyncio.wait_for(self.mic.stdout.readexactly(3200),5)
                for q in (self.audio,self.priority):
                    if q.full():q.get_nowait()
                    q.put_nowait(block)
        except (OSError,EOFError,asyncio.TimeoutError):
            self.discard()
            self.audio.put_nowait(None)

    async def listen(self):
        try:
            while True:
                block=await self.priority.get()
                block+=await self.priority.get()
                if self.state.get('muted'):continue
                if await asyncio.to_thread(detected,self.engine,block,self.phrase):
                    logging.getLogger('manu').info('Arrêt vocal prioritaire')
                    self.state['request_stop']()
                    return
        except Exception as exc:
            logging.getLogger('manu').warning('Détection prioritaire indisponible (%s)',type(exc).__name__)

    async def close(self):
        for task in self.tasks:task.cancel()
        await asyncio.gather(*self.tasks,return_exceptions=True)
        from .local import terminate
        await terminate(self.mic)

"""Local priority phrase detector. One USB capture shared with the conversation."""
import asyncio
import json
import logging
from .vocabulary import words as tokens, decoder, plain, spoken

DEFAULT='Manu stop'


def wake_phrases(phrase, name='Manu'):
    value = tokens(phrase)
    name = tokens(name)
    if value == 'wesh ' + name:
        return ('wesh ' + name, 'salut ' + name, 'bonjour ' + name, name)
    return (value,) if value else ()


def stop_phrases(phrase, name='Manu'):
    value = tokens(phrase or '')
    name = tokens(name)
    pair = (name + ' stop', 'stop ' + name)
    if value in pair:
        return pair
    return (value,) if value else ()


def validate(phrase, wake, name='Manu', speech=None):
    if not isinstance(phrase,str) or not isinstance(wake,str):raise ValueError('Phrase invalide.')
    if not tokens(wake) or len(tokens(wake).split())>7:
        raise ValueError('Choisis une phrase de réveil de 1 à 7 mots.')
    if not tokens(phrase) or len(phrase)>60 or len(tokens(phrase).split())>7:
        raise ValueError('Choisis une phrase d’arrêt courte, de 1 à 7 mots.')
    starts = wake_phrases(wake, name)
    stops = stop_phrases(phrase, name)
    model = getattr(speech, 'model', None)
    if model is not None:
        starts = [spoken(model, s) for s in starts]
        stops = [spoken(model, s) for s in stops]
        if not all((*starts, *stops)):
            raise ValueError('Le micro ne reconnaît pas tous ces mots. Garde le nom et choisis deux phrases en français, ou écris le nom comme il se prononce.')
    for start in starts:
        for stop in stops:
            if ' '+plain(stop)+' ' in ' '+plain(start)+' ':
                raise ValueError('La phrase d’arrêt doit être distincte du réveil.')
    return phrase.strip()


def matches_stop(text,phrase,name='Manu'):
    words=' '+plain(text)+' '
    return any(' '+plain(option)+' ' in words for option in stop_phrases(phrase,name))


def recognizer(speech,phrase,name='Manu',wake='wesh manu'):
    extras="mais non stoppe stop ça merci réponds maintenant la mer le mon me une tu et on un pas je nous en est pour de du il ton à dans des se avec voilà cette tout histoire".split()
    engine=decoder(speech, [*stop_phrases(phrase,name), *wake_phrases(wake,name)], extras)
    engine.SetWords(True)
    # Vosk's word-level partials contain committed words, unlike the rapidly
    # changing greedy partial text which can hallucinate the wake name.
    engine.SetPartialWords(True)
    return engine


def hypothesis(engine,pcm,phrase,name='Manu'):
    complete=engine.AcceptWaveform(pcm)
    data=json.loads(engine.Result() if complete else engine.PartialResult())
    text=data.get('text') or data.get('partial','')
    if len(text)>200:engine.Reset()
    match=matches_stop(text,phrase,name)
    words=data.get("result") or data.get("partial_result") or []
    confident=all(item.get("conf",1.)>=.65 for item in words if item.get("word")!="[unk]")
    return match,complete,bool(words) and confident and standalone(text,phrase,name)


def standalone(text,phrase,name='Manu'):
    """During speech, reject accidental subphrases in a longer hypothesis."""
    value=tokens(text)
    for command in stop_phrases(phrase,name):
        for prefix in ("","wesh ","salut ","bonjour "):
            if value in (prefix+command,prefix+command+" merci"):
                return True
    return False


class StopGate:
    # Require stability during playback, or a final result.
    # Keep listening-mode behaviour independent of speaker noise.
    def __init__(self):
        self.consecutive=0

    def accept(self,match,final,playing,isolated=True):
        if not playing:
            self.consecutive=0
            return match
        valid=match and isolated
        self.consecutive=self.consecutive+1 if valid else 0
        return valid and (final or self.consecutive>=3)


class Monitor:
    def __init__(self,mic,engine,phrase,state,name='Manu'):
        self.name=name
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
        gate=StopGate()
        echo_blocks=0
        try:
            while True:
                block=await self.priority.get()
                block+=await self.priority.get()
                if self.state.get('muted'):continue
                playing=self.state.get("speech_player") is not None or self.state.get("face")=="talk"
                # Final results for the last syllables arrive after ALSA drains.
                echo_blocks=6 if playing else max(0,echo_blocks-1)
                match,final,isolated=await asyncio.to_thread(hypothesis,self.engine,block,self.phrase,self.name)
                if gate.accept(match,final,echo_blocks>0,isolated):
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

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
    # Give a small Vosk grammar alternatives to forcing a command out of
    # ordinary French speech, especially the speaker's own output.
    grammar.extend("mais non stoppe stop manu ça merci réponds maintenant la mer le mon me une tu et on un pas je nous en est pour de du il ton à dans des se avec voilà cette tout histoire".split())
    engine=speech.cls(speech.model,16000,json.dumps(list(dict.fromkeys(grammar)),ensure_ascii=False))
    engine.SetWords(True)
    # Vosk's word-level partials contain committed words, unlike the rapidly
    # changing greedy partial text which can hallucinate the wake name.
    engine.SetPartialWords(True)
    return engine


def hypothesis(engine,pcm,phrase):
    complete=engine.AcceptWaveform(pcm)
    data=json.loads(engine.Result() if complete else engine.PartialResult())
    text=data.get('text') or data.get('partial','')
    if len(text)>200:engine.Reset()
    match=matches_stop(text,phrase)
    words=data.get("result") or data.get("partial_result") or []
    confident=all(item.get("conf",1.)>=.65 for item in words if item.get("word")!="[unk]")
    return match,complete,bool(words) and confident and standalone(text,phrase)


def standalone(text,phrase):
    """During speech, reject accidental subphrases in a longer hypothesis."""
    value=tokens(text)
    for command in stop_phrases(phrase):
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
                match,final,isolated=await asyncio.to_thread(hypothesis,self.engine,block,self.phrase)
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

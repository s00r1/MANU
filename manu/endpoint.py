"""Fin de parole locale pour blocs PCM mono de 100 ms."""
import ctypes as ct
import json
import re
from array import array
from collections import deque

CUE = re.compile(r"(?<![^\s,!?;.…])r[eé]ponds?[\s.!?,;…]*$", re.I)
# A model transcript is not a command. Only remove an isolated hand-off
# following a sentence boundary, never the verb in "le serveur répond".
REPLY_TAIL = re.compile(r"(?:^|(?<=[.!?…])|[,;\n])\s*r[eé]ponds?[\s.!?…]*$", re.I)


def split_cue(text):
    match = CUE.search(text)
    if not match:
        return text, False
    before = text[:match.start()].strip()
    if before.endswith((',', ';', '.', '!', '?', '…')):
        return before.rstrip(',;').rstrip(), True
    if re.search(r"\b(?:est|fait|a|reste|va|faut|sera)[ -](?:il|elle)$",before,re.I):
        return before,True
    if re.search(r"\b(il|elle|on|je|tu|qui|ne|me|te|lui|ça|ca|personne|pas|mot|verbe|"
                 r"dis|dit|traduis|[ée]pelle|r[ée]p[èe]te|prononce|[ée]cris|signifie)$", before, re.I):
        return text, False
    return before, True


def clean_reply(text, request=''):
    """Keep legitimate quotations, filter an isolated cue from text paths only."""
    text = text.strip()
    if re.search(r"\br[eé]ponds?\b", request, re.I):
        return text
    while True:
        match = REPLY_TAIL.search(text)
        if not match:
            return text
        text = text[:match.start()].rstrip()


def direct_cue(word):
    # The homophones répond / réponds share probability. Require a longer
    # final syllable when the acoustic score is split between spellings.
    if not CUE.fullmatch(word.get("word","")):
        return False
    confidence=word.get("conf",0.)
    duration=word.get("end",0.)-word.get("start",0.)
    return (confidence>=.8 and duration>=.22) or (confidence>=.55 and duration>=.36)


class ReplyCue:
    """Check only the tail of a pause, independently of open vocabulary Vosk."""
    def __init__(self,speech):
        alternatives=['répond','réponds','stop manu','manu stop','[unk]','réponse',
                      'qui répond','il répond','personne ne répond','quelle heure est il',
                      'donne moi','bonjour','demain','attends']
        self.engine=speech.cls(speech.model,16000,json.dumps(alternatives,ensure_ascii=False))
        self.engine.SetWords(True)

    def matches(self,pcm):
        self.engine.Reset()
        self.engine.AcceptWaveform(pcm[-39040:])
        result=json.loads(self.engine.FinalResult())
        words=result.get('result',[])
        if not words or not split_cue(result.get('text',''))[1]:return False
        last=words[-1]
        return last.get('conf',0)>=.72 and last.get('end',0)-last.get('start',0)>=.22


class VoiceDetector:
    """Five WebRTC decisions per 100 ms of 16 kHz mono PCM."""
    handle=None

    def __init__(self):
        try:
            lib=ct.CDLL('libwebrtc-audio-processing-1.so.3')
            ptr=ct.c_void_p
            lib.WebRtcVad_Create.restype=ptr
            lib.WebRtcVad_Init.argtypes=[ptr]
            lib.WebRtcVad_set_mode.argtypes=[ptr,ct.c_int]
            lib.WebRtcVad_Process.argtypes=[ptr,ct.c_int,ptr,ct.c_size_t]
            lib.WebRtcVad_Free.argtypes=[ptr]
            lib.WebRtcVad_Free.restype=None
        except (OSError,AttributeError):
            return
        self.lib=lib
        self.handle=lib.WebRtcVad_Create()
        if self.handle and (lib.WebRtcVad_Init(self.handle) or lib.WebRtcVad_set_mode(self.handle,2)):
            self.close()

    def close(self):
        if self.handle:
            self.lib.WebRtcVad_Free(self.handle)
            self.handle=None

    def __del__(self):
        self.close()

    def speech(self,pcm):
        if not self.handle or len(pcm)!=3200:return None
        votes=0
        for start in range(0,3200,640):
            vote=self.lib.WebRtcVad_Process(self.handle,16000,pcm[start:start+640],320)
            if vote<0:return None
            votes+=vote
        return votes>=2


class Endpoint:
    def __init__(self, conversational=False):
        self.cue=None
        self.detector=VoiceDetector() if conversational else None
        self.floor = 90. if conversational else 55.
        self.reset()

    def reset(self):
        self.lead = deque(maxlen=3)
        self.tail = deque(maxlen=13)
        self.active = False
        self.quiet = self.frames = self.pauses = 0
        self.partial = ""
        self.segments = []
        self.speaker = {}
        self.voiced_frames = self.chunk_frames = 0
        self.resume_block = None

    def accept(self, pcm):
        samples = array('h', pcm)[::5]
        power = (sum(x*x for x in samples)/max(1,len(samples)))**.5
        if self.detector:
            speech=self.detector.speech(pcm)
            # Quiet background on a high-gain USB mic still has nonzero RMS.
            # Keep estimating it during pauses, without absorbing loud speech.
            if speech is None:
                voiced=power>max(170,self.floor*2.15)
            else:
                # WebRTC keeps voting for speech for a while after a loud word.
                # At USB gain 100 the room alone often measures 70-130 RMS.
                threshold=max(145,self.floor*1.7)
                voiced=speech and power>threshold
            if not voiced:
                self.floor+=.08*(min(power,self.floor*1.6)-self.floor)
                self.floor=max(60.,self.floor)
            # Ignore a single transient in a pause. Replay the first block
            # when the next block confirms a real continuation.
            if voiced and not self.active:
                if self.resume_block is None:
                    self.resume_block=pcm
                    self.lead.append(pcm)
                    return b''
            if voiced and self.active and self.quiet>=3:
                if self.resume_block is None:
                    self.resume_block=pcm
                    self.frames+=1
                    return b''
                pcm=self.resume_block+pcm
            self.resume_block=None
        else:
            voiced=power > (max(72,self.floor*1.65) if self.active else max(95,self.floor*2.6))
            if not voiced and not self.active:
                self.floor+=.08*(power-self.floor)
        if voiced:
            self.voiced_frames+=1
            self.partial=""
        if not self.active:
            if not voiced:
                self.lead.append(pcm)
                return b''
            self.active = True
            pcm = b''.join(self.lead)+pcm
            self.lead.clear()
        if voiced and self.quiet>=3:
            self.pauses+=1
        self.quiet = 0 if voiced else self.quiet+1
        self.frames += 1
        self.chunk_frames += 1
        return pcm

    def transcript_tail(self):
        # Vosk can close a clause right before the last word ("qui" / "répond").
        return ' '.join(self.segments[-1:] + [self.partial]).strip()

    def delay(self):
        if split_cue(self.transcript_tail())[1]:
            return 2
        if re.search(r"\b(et|ou|mais|parce que|donc|avec|de|euh|alors|que|pour|un|une|le|la|les)$",self.partial,re.I):
            return 22 if self.voiced_frames>=25 else 16
        if self.voiced_frames>=50 or self.pauses>=2:
            return 19
        if self.voiced_frames>=20 or self.pauses or (self.detector and self.frames-self.quiet>=15):
            return 15
        return 10

    def remember(self, result):
        words=result.get('text','').strip()
        if words:self.segments.append(words)
        if result.get('spk_frames',0)>self.speaker.get('spk_frames',0):
            self.speaker={k:result[k] for k in ('spk','spk_frames') if k in result}

    def decode(self, recognizer, pcm):
        if self.cue:self.tail.append(pcm)
        data = self.accept(pcm)
        if not data:
            return None
        # The application owns the endpoint. Keep a little silence between
        # clauses but do not spend CPU decoding a long silent tail.
        if self.quiet<=(6 if self.detector else 3):
            if recognizer.AcceptWaveform(data):
                self.remember(json.loads(recognizer.Result()))
                self.chunk_frames=0
        if self.quiet in (2,3,6):
            self.partial=json.loads(recognizer.PartialResult()).get('partial','')
        cue=False
        # Do not let the small grammar overrule a verb in the full transcript.
        if self.quiet==2 and self.cue and not CUE.search(self.transcript_tail()):
            cue=self.cue.matches(b''.join(self.tail))
        if not cue and self.quiet < self.delay():
            # Bound Vosk decoder work without treating a chunk as a complete turn.
            if self.chunk_frames>=300 and not self.quiet:
                self.remember(json.loads(recognizer.FinalResult()))
                recognizer.Reset()
                self.chunk_frames=0
            return None
        partial, partial_cue = split_cue(self.partial)
        result=json.loads(recognizer.FinalResult())
        if partial_cue and partial and not split_cue(result.get('text',''))[0]:
            # A final result containing only the cue must not erase the question.
            result['text'] = partial
        self.remember(result)
        result.update(self.speaker)
        result['text']=' '.join(self.segments)
        self.reset()
        text, forced = split_cue(result.get('text',''))
        result['text'] = text
        result['forced'] = forced or ((partial_cue or cue) and not CUE.search(text))
        return result


def load_model(factory, root):
    """Tighten decoder search on ARMv7 without modifying shared Vosk files."""
    import platform
    import tempfile
    from pathlib import Path
    root = root.resolve()
    config = root/'conf'/'model.conf'
    if platform.machine() != 'armv7l' or not config.is_file():
        return factory(str(root))
    try:
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            (target/'conf').mkdir()
            for base in (root, root/'conf'):
                for path in base.iterdir():
                    if path not in (root/'conf', config):
                        (target/path.relative_to(root)).symlink_to(path)
            settings = config.read_text()
            for before, after in (('--max-active=7000','--max-active=1800'),
                                  ('--min-active=200','--min-active=100'),
                                  ('--beam=13.0','--beam=10.0'),
                                  ('--lattice-beam=4.0','--lattice-beam=2.5')):
                settings = settings.replace(before,after)
            (target/'conf'/'model.conf').write_text(settings)
            return factory(str(target))
    except (OSError, RuntimeError):
        return factory(str(root))

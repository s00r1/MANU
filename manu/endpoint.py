"""Fin de parole locale pour blocs PCM mono de 100 ms."""
import json
import re
from array import array
from collections import deque

CUE = re.compile(r"(?:^|[\s,!?;.]+)r[eé]ponds?[\s.!?,]*$", re.I)


def split_cue(text):
    match = CUE.search(text)
    if not match:
        return text, False
    before = text[:match.start()].strip()
    if re.search(r"\b(il|elle|on|je|tu|qui|ne|me|te|lui|ça|ca|personne|pas|mot)$", before, re.I):
        return text, False
    return before, True


class Endpoint:
    def __init__(self):
        self.floor = 55.
        self.reset()

    def reset(self):
        self.lead = deque(maxlen=3)
        self.active = False
        self.quiet = self.frames = self.pauses = 0
        self.partial = ""

    def accept(self, pcm):
        samples = array('h', pcm)[::5]
        power = (sum(x*x for x in samples)/max(1,len(samples)))**.5
        voiced = power > max(95, self.floor*2.6)
        if not voiced:
            self.floor += .08*(power-self.floor)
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
        return pcm

    def delay(self):
        if split_cue(self.partial)[1]:
            return 2
        if re.search(r"\b(et|ou|mais|parce que|donc|avec|de|euh|alors|que|pour|un|une|le|la|les)$",self.partial,re.I):
            return 14
        return 11 if self.pauses else 8

    def decode(self, recognizer, pcm):
        data = self.accept(pcm)
        if not data:
            return None
        # The application owns the endpoint. Keep a little silence between
        # clauses but do not spend CPU decoding a long silent tail.
        if self.quiet<=3:
            recognizer.AcceptWaveform(data)
        if self.quiet in (2,3):
            self.partial=json.loads(recognizer.PartialResult()).get('partial','')
        if self.quiet < self.delay() and self.frames < 300:
            return None
        result=json.loads(recognizer.FinalResult())
        self.reset()
        text, forced = split_cue(result.get('text',''))
        result['text'] = text
        result['forced'] = forced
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

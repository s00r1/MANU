"""Local turn routing: verify each utterance before sending it to the cloud."""
from dataclasses import dataclass
import time
from .local import identify,matches,cosine
from .enrollment import voice_vector

@dataclass(frozen=True)
class Decision:
    kind:str
    profile:str
    text:str=''

def route(profiles,current,result,threshold=.72,margin=.10,sleep_phrase=''):
    text=str(result.get('text','')).strip()
    if not text:return Decision('ignore',current)
    if sleep_phrase and matches(text,sleep_phrase):return Decision('sleep',current)
    vector=voice_vector(result)
    owner=identify(profiles,vector,threshold,margin)
    if owner=='invité' and vector:
        scores=[cosine(vector,x) for n,p in profiles.items() if n!='invité' and p.get('voice_consent') for x in p.get('voiceprints',[])]
        novel=not scores or max(scores)<threshold-margin
        if novel:return Decision('unknown','invité',text)
    if owner==current:return Decision('send',owner,text)
    return Decision('switch',owner,text)

class Metrics:
    def __init__(self):self.started=0.;self.samples=[];self.last=None;self.switches=0
    def begin(self):self.started=time.monotonic()
    def first_audio(self):
        if not self.started:return
        self.last=round((time.monotonic()-self.started)*1000)
        self.samples=(self.samples+[self.last])[-30:];self.started=0.
    def report(self):
        return {'dernier délai réponse ms':self.last,'médiane ms':sorted(self.samples)[len(self.samples)//2] if self.samples else None,'mesures':len(self.samples),'changements de voix':self.switches}

def text_turn(text):
    return {'clientContent':{'turns':[{'role':'user','parts':[{'text':text}]}],'turnComplete':True}}

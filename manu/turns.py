"""Local turn routing: verify each utterance before sending it to the cloud."""
from dataclasses import dataclass
import time
from .local import identify,matches,speaker_scores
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
        scores=speaker_scores(profiles,vector)
        novel=not scores or scores[0][0]<threshold-margin
        if novel:return Decision('unknown','invité',text)
    if owner==current:return Decision('send',owner,text)
    return Decision('switch',owner,text)

def note_speaker(state,config,result,profile):
    # Portal diagnostics are volatile. Never keep audio, embeddings or transcripts here.
    if not config.get('speaker_guard',True):
        state.pop('last_speaker',None)
        return
    if profile!='invité':
        outcome='matched'
    elif voice_vector(result) is None:
        outcome='short'
    else:
        scores=speaker_scores(config['profiles'],voice_vector(result))
        if not scores:outcome='empty'
        elif scores[0][0]<config['speaker_threshold']:outcome='unknown'
        else:outcome='ambiguous'
    state['last_speaker']=(time.monotonic(),outcome,profile)


def speaker_status(state,config):
    if not config.get('speaker_guard',True):
        return 'Audio direct actif. Choisis Profils vocaux pour identifier chaque personne.'
    last=state.get('last_speaker')
    if not last:return 'Pour tester ta voix, dis une phrase complète après le réveil, puis reviens ici.'
    when,outcome,profile=last
    if outcome=='matched':
        person=config['profiles'].get(profile,{})
        if not person.get('voice_consent') or not person.get('voiceprints'):
            return 'Le profil détecté a été retiré.'
        message='Voix reconnue — '+profile+'.'
    else:
        message='Mode invité. '+{
            'short':'Voix trop brève ou peu audible. Essaie une phrase de plusieurs secondes.',
            'empty':'Aucune voix apprise au moment du test.',
            'unknown':'Aucune correspondance fiable. Si ton profil existe, réapprends ta voix dans Profils.',
            'ambiguous':'Deux voix se ressemblent. Réessaie seul, au calme.'
        }[outcome]
    minutes=max(0,int(time.monotonic()-when)//60)
    age=f'il y a {minutes} min' if minutes else 'il y a moins d’une minute'
    return 'Dernière vérification ('+age+'). '+message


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

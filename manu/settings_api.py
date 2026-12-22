"""K1 settings shared by the small HTML form and its local HTTP API."""
from html import escape
from pathlib import Path
import copy,json,secrets
from .tempo import OFFSETS,combination,suggested
from .audio import VOICES
from .core import edit_keys, shared_pool
from .voice import BANK
from .turns import speaker_status
from . import priority, identity
from .styles import REGISTERS
from .personality import PRESETS, DEFAULT_PERSONALITY, style_text

TEMPLATE=Path(__file__).with_name('home.html')


def register(c):
    return c.get('personality',{}).get('register',DEFAULT_PERSONALITY['register'])


def status(store,state):
    c=store.config
    return {'name':c['name'],'wake_phrase':c['wake_phrase'],'stop_phrase':c['stop_phrase'],
            'confirmation':identity.confirmation(c),'register':register(c),'configured':bool(c['keys']), 'model':c['model'], 'voice':c['voice'],
            'volume':c['volume'], 'speaker_guard':c.get('speaker_guard',True),
            'profiles':max(0,len(c['profiles'])-1),
            'oled':state.get('oled_status','Non vérifié'),
            'local_voice':(BANK/'ready.wav').exists()}


def home(store,state,token):
    c=store.config
    labels={'Puck':'Puck · Pote chambreur','Kore':'Kore · Assurée','Aoede':'Aoede · Légère',
            'Charon':'Charon · Posée','Zephyr':'Zephyr · Claire'}
    options=''.join('<option value="'+escape(v)+'"'+(' selected' if v==c['voice'] else '')+'>'+
                    escape(labels.get(v,v))+'</option>' for v in dict.fromkeys([c['voice'],*labels,*VOICES]))
    import re
    registers=''.join('<option data-example="'+escape(REGISTERS[name][1],quote=True)+'"'+(' selected' if name==register(c) else '')+'>'+escape(name)+'</option>'
                      for name in PRESETS['register'][1])
    enrolled=sum(bool(p.get('voiceprints') and p.get('voice_consent'))
                 for n,p in c['profiles'].items() if n!='invité')
    values={'name':escape(c['name']),'style':escape(style_text(c)),
            'speakercheck':escape(speaker_status(state,c)),'learned':str(enrolled),'registers':registers,'csrf':token,'ssid':escape(c.get('wifi_ssid',''),quote=True),
            'volume':str(int(c['volume'])),'voices':options,
            'mode':'Clé enregistrée' if c['keys'] else 'Clé à ajouter',
            'guard':'selected' if c.get('speaker_guard',True) else '',
            'direct':'' if c.get('speaker_guard',True) else 'selected',
            'stop':escape(c.get('stop_phrase',priority.DEFAULT),quote=True),
            'wake':escape(c.get('wake_phrase',''),quote=True)}
    for key in ('language','intensity','intonation','character','pitch','pace','length','address'):
        active=c.get('personality',{}).get(key,DEFAULT_PERSONALITY[key])
        values[key]=''.join('<option'+(' selected' if name==active else '')+'>'+escape(name)+'</option>' for name in PRESETS[key][1])
    values['tempo']=json.dumps([OFFSETS,c.get('speech_rates',{})]).replace('<',r'\u003c')
    return re.sub(r'@@([a-z]+)@@',lambda m:values[m[1]],TEMPLATE.read_text('utf-8'))


def update(store,state,data):
    with store.lock:
        c=store.config
        patch=identity.resolve(c,data,state)
        if 'style' in data:
            if len(data['style'])>4000:raise ValueError('Limite les instructions à 4 000 caractères.')
            patch['style']=data['style'].replace('\r\n','\n').strip()
        if data.get('new_profile','').strip():
            name=identity.label(data['new_profile'])
            if len(name)>60 or not priority.tokens(name):raise ValueError('Vérifie le prénom du nouveau profil.')
            if any(priority.plain(k)==priority.plain(name) for k in c['profiles']):
                raise ValueError('Ce prénom existe déjà. Ouvre Profils pour réapprendre une voix.')
            if c.get('enroll_profile'):
                raise ValueError('Un apprentissage est déjà prévu. Appuie sur K2 pour le terminer.')
            patch['profiles']={**c['profiles'],name:dict(style='',tone='',preferences='',personality={},voice_consent=False)}
            patch.update(active_profile=name,enroll_profile=name)
        if 'volume' in data:
            try:volume=int(data['volume'])
            except (TypeError,ValueError):raise ValueError('Volume incorrect.')
            if not 0<=volume<=100:raise ValueError('Choisis un volume entre 0 et 100.')
            patch['volume']=volume
        if 'voice' in data:
            if data['voice'] not in VOICES:raise ValueError('Voix inconnue.')
            patch['voice']=data['voice']
        for key in ('language','intensity','intonation','character','pitch','pace','length','address'):
            if key in data:
                if data[key] not in PRESETS[key][1]:raise ValueError('Réglage de voix inconnu.')
                patch.setdefault('personality',dict(c.get('personality',{})))[key]=data[key]
        if 'register' in data:
            if data['register'] not in PRESETS['register'][1]:raise ValueError('Style inconnu.')
            patch['personality']={**patch.get('personality',c.get('personality',{})),'register':data['register'],**({'language':'Français'} if 'language' not in data and data['register']!=register(c) else {})}
        if 'speech_rate' in data:
            settings={**DEFAULT_PERSONALITY,**patch.get('personality',c.get('personality',{}))}
            key=combination(settings)
            rates=dict(c.get('speech_rates',{}))
            value=str(data['speech_rate'])
            if not (value.isdecimal() and len(value)<=3 and 70<=int(value)<=140):
                raise ValueError('Débit attendu entre 70 et 140 %.')
            if int(value)==suggested(settings):rates.pop(key,None)
            else:rates[key]=int(value)
            patch['speech_rates']=rates
        if 'mode' in data:
            if data['mode'] not in ('guard','direct'):raise ValueError('Mode inconnu.')
            patch['speaker_guard']=data['mode']=='guard'
        if 'wifi_ssid' in data:
            val=data['wifi_ssid'].strip()
            if not val or len(val.encode())>32:raise ValueError('Vérifie le nom du réseau Wi-Fi.')
            patch['wifi_ssid']=val
        if data.get('wifi_password'):
            patch['wifi_password']=data['wifi_password']
        elif patch.get('wifi_ssid',c['wifi_ssid'])!=c['wifi_ssid']:
            patch['wifi_password']=''
        new=data.get('api_key','').strip()
        if new:
            if len(new)<16 or len(new)>512 or any(x.isspace() for x in new):
                raise ValueError('Vérifie la clé Gemini.')
            patch['keys']=edit_keys(c['keys'],new)
            if new not in patch['keys']:raise ValueError('Liste de clés pleine.')
        if any(patch.get(k,c[k])!=c[k] for k in ('style','name')):
            patch['instruction_epoch']=secrets.token_hex(8)
        old=copy.copy(c)
        try:
            c.update(patch)
            store.save()
        except Exception:
            c.clear()
            c.update(old)
            raise
        shared_pool(state,c['keys'])
    return status(store,state)

"""ALSA enumeration, bounded PCM gain and private audio diagnostics."""
from array import array
import sys, math, subprocess, re, threading
from pathlib import Path

VOICES = 'Zephyr Puck Charon Kore Fenrir Leda Orus Aoede Callirrhoe Autonoe Enceladus Iapetus Umbriel Algieba Despina Erinome Algenib Rasalgethi Laomedeia Achernar Alnilam Schedar Gacrux Pulcherrima Achird Zubenelgenubi Vindemiatrix Sadachbia Sadaltager Sulafat'.split()

def gain(data, percent=100, gate=0):
    if len(data)%2: raise ValueError('PCM 16 bits invalide')
    if percent==100 and not gate:return data
    a=array('h');a.frombytes(data)
    if sys.byteorder!='little':a.byteswap()
    if gate and peak(a)<gate:return bytes(len(data))
    if percent!=100:
        a=array('h',(max(-32768,min(32767,round(x*percent/100))) for x in a))
    if sys.byteorder!='little':a.byteswap()
    return a.tobytes()

def peak(a):return round(max((abs(x) for x in a),default=0)*100/32768)

def level(data):
    a=array('h');a.frombytes(data)
    if sys.byteorder!='little':a.byteswap()
    return peak(a)

def devices(cmd):
    try:
        p=subprocess.run([cmd,'-L'],capture_output=True,text=True,timeout=4,check=True)
        out=['default']
        for line in p.stdout.splitlines():
            if line and not line[0].isspace() and line!='null' and re.fullmatch(r'[\w:.,=+/-]{1,180}',line):out.append(line)
        return list(dict.fromkeys(out))
    except (OSError,subprocess.SubprocessError):return ['default']

def physical_devices(cmd, sys_root='/sys/class/sound'):
    """Identify physical PCM devices by stable ALSA card ID, not card index."""
    if cmd not in ('arecord','aplay'):raise ValueError('Direction audio invalide')
    try:
        p=subprocess.run([cmd,'-l'],capture_output=True,text=True,timeout=4,check=True,env={**__import__('os').environ,'LC_ALL':'C'})
    except (OSError,subprocess.SubprocessError):return {}
    found={}
    for line in p.stdout.splitlines():
        m=re.match(r'^card\s+(\d+):\s+([\w-]+)\s+\[([^\]]+)\],\s+device\s+(\d+):\s+(.+)
    return gain(data,c.get('mic_gain',100),c.get('noise_gate',0))

def output_audio(data,c):return gain(data,c.get('volume',70))

_lock=threading.Lock()
def test_audio(kind,c):
    if not _lock.acquire(blocking=False):return 'Un test audio est déjà en cours.'
    try:
        if kind=='speaker':
            pcm=array('h',(round(8000*math.sin(2*math.pi*660*i/24000)*min(1,i/300,(24000-i)/300)) for i in range(24000)))
            if sys.byteorder!='little':pcm.byteswap()
            raw=output_audio(pcm.tobytes(),c)
            subprocess.run(['aplay','-q','-D',c['speaker'],'-t','raw','-f','S16_LE','-c','1','-r','24000'],input=raw,check=True,timeout=7,capture_output=True)
            return 'Signal sonore envoyé au haut-parleur. Vérifie que tu l’entends.'
        if kind=='mic':
            raw=subprocess.run(['arecord','-q','-D',c['mic'],'-t','raw','-f','S16_LE','-c','1','-r','16000','-d','3'],capture_output=True,check=True,timeout=8).stdout
            if not raw:return 'Le micro ne renvoie aucune donnée.'
            processed=normalize_audio(raw,c);before=level(raw);after=level(processed)
            subprocess.run(['aplay','-q','-D',c['speaker'],'-t','raw','-f','S16_LE','-c','1','-r','16000'],input=output_audio(processed,c),check=True,timeout=8,capture_output=True)
            return f'Micro : niveau crête {before} % (après réglage : {after} %). '+('Signal très faible. ' if after<5 else 'Saturation possible. ' if after>=98 else 'Signal détecté. ')+'Réécoute effectuée ; aucun enregistrement conservé.'
        return 'Test inconnu.'
    except (OSError,subprocess.SubprocessError,ValueError):return 'Échec audio : vérifie le périphérique ALSA, le branchement et les pilotes.'
    finally:_lock.release()
,line)
        if not m:continue
        idx,card,desc,dev,detail=m.groups()
        try:
            path=(Path(sys_root)/('card'+idx)/'device').resolve(strict=True)
            usb=any((parent/'idVendor').is_file() for parent in (path,*path.parents))
        except OSError:usb=False
        info=(card+' '+desc+' '+detail).lower()
        usb=usb or bool(re.search(r'\busb\b|usbaudio',info))
        analog=not usb and bool(re.search(r'codec|analog|analogue|sun4i|sun8i|audiocodec',info)) and 'hdmi' not in info
        kind='usb' if usb else 'jack' if analog else 'other'
        prefix=('Micro USB' if cmd=='arecord' else 'Enceinte USB') if usb else ('Entrée analogique' if cmd=='arecord' else 'Jack 3,5 mm du NanoHat') if analog else 'Périphérique audio'
        value=f'plughw:CARD={card},DEV={dev}'
        found[value]={'label':f'{prefix} — {desc} / {detail}', 'kind':kind}
    return found

def audio_choices(cmd):
    physical=physical_devices(cmd)
    labels={'default':'Automatique (ALSA)'}
    labels.update({v:info['label'] for v,info in physical.items()})
    for v in devices(cmd):
        if v!='default' and v not in labels:labels[v]='Avancé — '+v
    return labels

def normalize_audio(data,c):
    return gain(data,c.get('mic_gain',100),c.get('noise_gate',0))

def output_audio(data,c):return gain(data,c.get('volume',70))

_lock=threading.Lock()
def test_audio(kind,c):
    if not _lock.acquire(blocking=False):return 'Un test audio est déjà en cours.'
    try:
        if kind=='speaker':
            pcm=array('h',(round(8000*math.sin(2*math.pi*660*i/24000)*min(1,i/300,(24000-i)/300)) for i in range(24000)))
            if sys.byteorder!='little':pcm.byteswap()
            raw=output_audio(pcm.tobytes(),c)
            subprocess.run(['aplay','-q','-D',c['speaker'],'-t','raw','-f','S16_LE','-c','1','-r','24000'],input=raw,check=True,timeout=7,capture_output=True)
            return 'Signal sonore envoyé au haut-parleur. Vérifie que tu l’entends.'
        if kind=='mic':
            raw=subprocess.run(['arecord','-q','-D',c['mic'],'-t','raw','-f','S16_LE','-c','1','-r','16000','-d','3'],capture_output=True,check=True,timeout=8).stdout
            if not raw:return 'Le micro ne renvoie aucune donnée.'
            processed=normalize_audio(raw,c);before=level(raw);after=level(processed)
            subprocess.run(['aplay','-q','-D',c['speaker'],'-t','raw','-f','S16_LE','-c','1','-r','16000'],input=output_audio(processed,c),check=True,timeout=8,capture_output=True)
            return f'Micro : niveau crête {before} % (après réglage : {after} %). '+('Signal très faible. ' if after<5 else 'Saturation possible. ' if after>=98 else 'Signal détecté. ')+'Réécoute effectuée ; aucun enregistrement conservé.'
        return 'Test inconnu.'
    except (OSError,subprocess.SubprocessError,ValueError):return 'Échec audio : vérifie le périphérique ALSA, le branchement et les pilotes.'
    finally:_lock.release()

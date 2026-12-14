"""ALSA enumeration, bounded PCM gain and private audio diagnostics."""
from array import array
import sys, math, subprocess, re, threading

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

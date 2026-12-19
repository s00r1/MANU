"""No secrets or network requests: an authenticated read-only diagnostic report."""
import os, shutil, pathlib, platform, subprocess, time
from . import __version__
from .audio import audio_choices, physical_devices

def available(command, device):
    if device == 'default':
        return bool(physical_devices(command))
    return device in audio_choices(command)


def report(store,state):
    c=store.config
    def command(args):
        try:return subprocess.run(args,capture_output=True,text=True,timeout=3,check=False).stdout.strip()[:400]
        except (OSError,subprocess.SubprocessError):return ''
    def exists_model(name):return (store.path/'models'/name/'.manu-installed').is_file()
    pool=state.get('key_pool')
    metrics=state.get('metrics');room=state.get('room')
    return {'discussion':room.report() if room else {},'performances':metrics.report() if metrics else {},'version':__version__,'système':platform.platform(),'architecture':platform.machine(),'espace libre Mo':shutil.disk_usage(store.path).free//1048576,'charge':list(os.getloadavg()) if hasattr(os,'getloadavg') else [],'mode':state.get('face','?'),'micro coupé':bool(state.get('muted')),'OLED':state.get('oled_status','Non vérifié'),'I2C': [p.name for p in pathlib.Path('/dev').glob('i2c-*')],'GPIO': [p.name for p in pathlib.Path('/dev').glob('gpiochip*')],'micro disponible':available('arecord',c['mic']),'sortie disponible':available('aplay',c['speaker']),'Wi-Fi interface':c['interface'],'Wi-Fi état':command(['nmcli','-g','GENERAL.STATE','device','show',c['interface']]),'modèle français':exists_model('vosk-model-small-fr-0.22'),'modèle interlocuteurs':exists_model('vosk-model-spk-0.4'),'horloge NTP':command(['timedatectl','show','-p','NTPSynchronized','--value']),'clés':pool.status() if pool else [{'index':i+1,'available':None,'active':False} for i in range(len(c['keys']))],'outil audio':{p:bool(shutil.which(p)) for p in ['arecord','aplay','mpv','espeak-ng']}}

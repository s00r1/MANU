"""Tempo of speech only. Sonic consumes mono signed 16-bit PCM."""
import ctypes as ct
from functools import lru_cache
import logging
from .languages import SPEED
from .personality import effective

OFFSETS = {
    'language': SPEED,
    'register': {
        'Courant':0,'Familier':3,'Banlieue / verlan':5,'Franco-arabe':2,'Soutenu':-6,
        'Professionnel':-2,'Très poli':-4,'Décontracté':-3,'Argot français':3,
        'Pédagogique':-8,'Minimaliste':4,'Verlan intensif':7,'Marseillais':3,
        'Québécois':-2,'Ch’ti':-1,'Franglais':4,'Gamer':7,'Rap et punchlines':9,
        'Poétique':-9,'Vieille école':-5,'Scientifique':-6,'Sportif':8,
        'Cinéma noir':-10,'Sans détour':6},
    'intonation': {
        'Naturelle':0,'Douce':-6,'Dynamique':6,'Expressive':2,'Posée':-8,'Enjouée':4,
        'Monotone':-2,'Théâtrale':-3,'Narrateur':-5,'Confidentielle':-7,'Ironique':-2,
        'Pince-sans-rire':-3,'Moqueuse':3,'Mordante':5,'Complice':-1,'Blasée':-7,
        'Solaire':4,'Mystérieuse':-9,'Solennelle':-10,'Rassurante':-6,'Épique':2,'Survoltée':10},
    'character': {
        'Compagnon chaleureux':-2,'Pote chambreur':2,'Ami taquin':3,'Humoriste':4,
        'Assistant professionnel':0,'Majordome':-4,'Coach motivant':6,'Confident discret':-5,
        'Professeur patient':-6,'Robot de science-fiction':-1,'Présentateur radio':5,
        'Personnalité neutre':0,'Roi de la vanne':5,'Râleur attachant':2,'Grand frère':-2,
        'Détective':-3,'Avocat du diable':1,'Conteur':-5,'Philosophe':-6,'Optimiste':3,
        'Technicien':-2,'Commentateur sportif':8,'Comique absurde':4},
    'intensity': {'Léger':-2,'Marqué':0,'Très marqué':2},
    'pitch': {'Naturelle':0,'Grave':-2,'Très grave':-4,'Médium':1,'Aiguë':4,'Légèrement aiguë':2},
    'pace': {'Normal':0,'Très lent':-22,'Lent':-12,'Rapide':12,'Très rapide':22,'Variable et naturel':0}
}


def combination(p):
    return '|'.join(p[k] for k in OFFSETS)


def suggested(p):
    return max(70,min(140,100+sum(values[p[k]] for k,values in OFFSETS.items())))


def percent(c, profile, language=None):
    p=effective(c,profile)
    if language in SPEED:p["language"]=language
    auto=suggested(p)
    value=c.get('speech_rates',{}).get(combination(p),auto)
    return value if type(value) is int and 70<=value<=140 else auto


@lru_cache(maxsize=1)
def library():
    try:
        lib=ct.CDLL('libsonic.so.0')
        ptr,num=ct.c_void_p,ct.c_int
        for name,result,args in [
            ('CreateStream',ptr,[num,num]),('SetSpeed',None,[ptr,ct.c_float]),
            ('WriteShortToStream',num,[ptr,ptr,num]),('FlushStream',num,[ptr]),
            ('SamplesAvailable',num,[ptr]),('ReadShortFromStream',num,[ptr,ptr,num]),
            ('DestroyStream',None,[ptr])]:
            fn=getattr(lib,'sonic'+name)
            fn.argtypes=args
            fn.restype=result
        return lib
    except (OSError,AttributeError):
        logging.warning('libsonic0 indisponible, débit original')
        return None


class Tempo:
    stream=None

    def __init__(self,c,profile,rate=24000,language=None):
        speed=percent(c,profile,language)
        if speed!=100 and library():
            self.lib=library()
            self.stream=self.lib.sonicCreateStream(rate,1)
            if self.stream:self.lib.sonicSetSpeed(self.stream,speed/100)

    def close(self):
        if self.stream:
            self.lib.sonicDestroyStream(self.stream)
            self.stream=None

    def __del__(self):
        self.close()

    def feed(self,pcm=b'',final=False):
        if not self.stream:return pcm
        lib,s=self.lib,self.stream
        try:
            if pcm and not lib.sonicWriteShortToStream(s,pcm,len(pcm)//2):
                self.close()
                return pcm
            if final:lib.sonicFlushStream(s)
            count=lib.sonicSamplesAvailable(s)
            if count<=0:return b''
            buf=ct.create_string_buffer(count*2)
            n=lib.sonicReadShortFromStream(s,buf,count)
            return buf.raw[:2*n]
        finally:
            if final:self.close()

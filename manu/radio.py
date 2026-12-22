"""Radio playback and French control phrases."""
import asyncio
import json
import re
import socket
from .languages import NAMES,request

FRENCH='Chante France'
OLD_RTL='http://streaming.radio.rtl2.fr/rtl2-1-44-128'
RTL='https://icecast.rtl2.fr/rtl2-1-44-128'
STATIONS={FRENCH:'https://chantefrance.ice.infomaniak.ch/chantefrance-128.mp3',
          'FIP':'https://icecast.radiofrance.fr/fip-midfi.mp3',
          'FIP Rock':'https://icecast.radiofrance.fr/fiprock-midfi.mp3'}
RAP_FR={
    'Générations Rap FR':'https://generationfm-rap.ice.infomaniak.ch/generationfm-rap-high.mp3',
    'Skyrock 100 % français':'https://icecast.skyrock.net/s/francais_aac_128k',
    'Générations Rap FR Gold':'https://gene-wr06.ice.infomaniak.ch/gene-wr06.mp3',
    'Skyrock':'https://icecast.skyrock.net/s/natio_mp3_128k',
}
STATIONS.update(RAP_FR)
BACKUP='https://chantefrance.ice.infomaniak.ch/chantefrance-96.aac'

def station_query(q):
    q=q.replace('rtl deux','rtl2').replace('r t l deux','rtl2')
    words=set(q.split())
    generic=set("de la une des du un peu en au toi tu que qui je veux comme prefere le moi fais plaisir musique variete varietes chansons chanson radio francais francaise francaises france a ton choix choisis hasard n importe quelle quoi ce te plait s il pop titre titres chante".split())
    if words<=generic and words.intersection('radio musique francais francaise francaises choix choisis hasard'.split()):
        return FRENCH
    return q

def control(s):
    language=request(s)
    if language:return "language",language
    s=re.sub(r'^(?:(?:wesh |salut |bonjour )?manu |peux tu |tu peux |s il te plait )+','',s)
    s=s.replace('la tonalite en','la tonalite').replace('la tonalite plus','la tonalite').replace('tonalite en','tonalite')
    s=re.sub(r' (?:s il te plait|merci|manu)$','',s)
    voice=re.fullmatch(r'(baisse|baisser|diminue|reduis|monte|monter|augmente|mets|met|regle)(?: moi)?(?: un peu)? (?:ta voix|ton volume|ton son|le (?:son|volume) de ta voix|le volume de ta parole)(?: un peu)?(?: (a|de) (\d{1,3})(?: pour cent)?)?',s)
    if voice:
        if voice[2]=='a':return 'voice_volume',min(100,int(voice[3]))
        if voice[1] in ('met','mets','regle'):return None
        sign=-1 if voice[1] in ('baisse','baisser','diminue','reduis') else 1
        return 'voice_step',sign*int(voice[3] or 10)
    if s in ('parle moins fort','parle plus bas','tu parles trop fort','moins fort quand tu parles'):return 'voice_step',-10
    if s in ('parle plus fort','parle plus haut'):return 'voice_step',10
    if re.fullmatch(r'(?:arrete|arreter|coupe|stop|stoppe|eteins|enleve)(?: moi)?(?: la| le)?(?: radio| musique| son| poste| lecture| youtube| you tube| chanson| morceau)?',s):
        return 'stop',None
    m=re.fullmatch(r'(monte|augmente|hausse|mets|met|baisse|diminue|descends|reduit|reduis)(?: moi)?(?: un peu)?(?: le| la)? (?:son|volume|musique|radio)(?: de la radio| de la musique| de ta voix)?(?: un peu)?(?: (?:a|de) (\d{1,3})(?: pour cent)?)?',s)
    if m:
        if m[2] and ' a ' in s:return 'volume',min(int(m[2]),100)
        if m[1] in ('mets','met'):return None
        return 'step',(-1 if m[1] in ('baisse','diminue','descends','reduit','reduis') else 1)*int(m[2] or 10)
    if s in ('plus fort','moins fort','parle plus fort','parle moins fort','son plus fort','son moins fort'):
        return 'step',-10 if 'moins' in s else 10
    if s in ('mets la radio plus fort','mets le son plus fort'):return 'step',10
    if s in ('mets la radio moins fort','mets le son moins fort'):return 'step',-10
    if s=='parle normalement':return 'register','Courant'
    m=re.fullmatch(r'(?:parle|parles|reponds|repond|passe|mets|met|change|prends|adopte|utilise|sois)(?: moi)?(?: avec| sur)?(?: une| un| la| le| de| ta| ton)?(?: voix| ton| style| langage| langue| tonalite| mode| registre)?(?: en mode| en| au| a| plus| francais)? (.+)',s)
    if not m:return None
    target=m[1].removeprefix('francais ').replace('franco arabe','franco-arabe')
    for key,options in (
        ('register',{'franco-arabe':'Franco-arabe','familier':'Familier','soutenu':'Soutenu','normal':'Courant','courant':'Courant','banlieue':'Banlieue / verlan'}),
        ('pitch',{'grave':'Grave','aigue':'Aiguë','aigu':'Aiguë','naturelle':'Naturelle'}),
        ('intonation',{'doux':'Douce','douce':'Douce','calme':'Posée','dynamique':'Dynamique','joyeux':'Enjouée','expressive':'Expressive'}),
        ('language',NAMES)):
        if target in options:return key,options[target]
    return None

COMMANDS=['coupe youtube','arrête youtube','stop youtube','coupe la chanson','arrête la musique','coupe le morceau','baisse ta voix','monte ta voix','baisse ton volume','augmente ton volume','parle plus bas','coupe la radio','arrête la radio','stop la radio','coupe la musique','stop musique',
          'monte le son','baisse le son','monte le volume','baisse le volume','augmente le volume','diminue le volume',
          'plus fort','moins fort','parle plus fort','parle moins fort','parle plus grave','parle plus aigu',
          'prends une voix plus grave','prends une voix plus douce','prends un ton calme','parle normalement',
          'passe en mode franco arabe','parle en franco arabe','parle en français','parle en anglais','parle en arabe',
          'parle en espagnol','parle en italien','parle en allemand','parle en français familier','parle en français soutenu']

COMMANDS.extend('parle en '+name for name in ('arabe marocain','arabe algérien','arabe tunisien','portugais','japonais','chinois','russe','turc','néerlandais'))

class Channel:
    """Private mpv socket. Wait for decoded playback and acknowledge volume changes."""
    async def start(self,url,device,volume,remote=False):
        self.lock=asyncio.Lock()
        client,child=socket.socketpair()
        try:
            self.proc=await asyncio.create_subprocess_exec(
                'mpv','--no-config','--no-video','--really-quiet','--no-ytdl','--ao=alsa',
                '--audio-device=alsa/'+device,'--volume='+str(volume),'--network-timeout=6',
                *(['--access-references=no','--demuxer-lavf-o=protocol_whitelist=[http,https,tcp,tls,crypto,httpproxy]'] if remote else []),
                '--input-ipc-client=fd://'+str(child.fileno()),'--',url,
                pass_fds=(child.fileno(),),stdout=asyncio.subprocess.DEVNULL,stderr=asyncio.subprocess.DEVNULL)
            self.reader,self.writer=await asyncio.open_connection(sock=client)
        except BaseException:
            client.close()
            raise
        finally:child.close()
        await self.until(lambda msg:msg.get('event')=='playback-restart')

    async def until(self,done):
        while line:=await self.reader.readline():
            msg=json.loads(line)
            if msg.get('event')=='end-file':break
            if done(msg):return msg
        raise ConnectionError('Flux arrêté')

    async def volume(self,value):
        async with self.lock:await self._volume(value)

    async def _volume(self,value):
        self.writer.write((json.dumps({'command':['set_property','volume',value],'request_id':1})+'\n').encode())
        await self.writer.drain()
        reply=await self.until(lambda msg:msg.get('request_id')==1)
        if reply.get('error')!='success':raise ConnectionError('Volume refusé')

    async def close(self):
        if hasattr(self,'writer'):self.writer.close()
        if hasattr(self,'proc'):
            if self.proc.returncode is None:
                try:self.proc.kill()
                except ProcessLookupError:pass
            await self.proc.wait()


def heard(words):
    # Match the most recent complete phrase even with radio noise on either side.
    words=words.replace('baisse le fort','baisse le son').replace('monte le fort','monte le son')
    padded=' '+words.replace('[unk]',' ').strip()+' '
    from .vocabulary import plain
    padded=' '+plain(padded)+' '
    matches=[(padded.rfind(' '+plain(cmd)+' '),len(cmd),cmd) for cmd in COMMANDS]
    pos,_,phrase=max(matches)
    return phrase if pos>=0 else None


def listen(recognizer,pcm,armed=False,wake='wesh manu',stop_phrase='Manu stop',name='Manu'):
    from .priority import matches_stop,wake_phrases,plain
    done=recognizer.AcceptWaveform(pcm)
    result=json.loads(recognizer.Result() if done else recognizer.PartialResult())
    text=result.get('text') or result.get('partial','')
    if matches_stop(text,stop_phrase,name):
        recognizer.Reset()
        return 'priority_stop'
    # A broadcast can contain command words. Require an address first.
    text=plain(text)
    greeting=next((plain(phrase) for phrase in wake_phrases(wake,name) if ' '+plain(phrase)+' ' in ' '+text+' '),None)
    addressed=bool(greeting)
    tail=text.rsplit(greeting,1)[-1] if addressed else text
    phrase=heard(tail) if armed or addressed else None
    if phrase or len(text)>220:recognizer.Reset()
    if phrase:return phrase
    if greeting and not armed and (greeting!=plain(name) or plain(wake)==greeting):return 'manu'
    return ''

import asyncio, os, logging, threading, signal, subprocess, contextlib, argparse, re, secrets
from .core import Store
from .live import Live
from .hardware import eyes,buttons,setup_qr,qr_matrix
from .portal import create_portal
from .alarms import Alarms
from .face import Envelope
from .local import Local, Music
from .scenarios import Runner
log=logging.getLogger('manu')
async def command(*args):
    p=await asyncio.create_subprocess_exec(*args,stdout=asyncio.subprocess.DEVNULL,stderr=asyncio.subprocess.DEVNULL)
    try:return await asyncio.wait_for(p.wait(),45)==0
    except asyncio.TimeoutError:p.kill();await p.wait();return False
async def connected(iface,ssid):
    try:
        p=await asyncio.create_subprocess_exec('iw','dev',iface,'link',stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
        data,_=await asyncio.wait_for(p.communicate(),5)
        return p.returncode==0 and any(line.strip()==b'SSID: '+ssid.encode() for line in data.splitlines())
    except OSError:
        return False
    except asyncio.TimeoutError:
        p.kill()
        await p.wait()
        return False

async def join_wifi(iface,config):
    ssid=config['wifi_ssid']
    if not ssid or await connected(iface,ssid):
        return True
    # Reuse an existing NetworkManager profile even before the first scan.
    if not config.get('wifi_password') and await command(
            'nmcli','--wait','15','connection','up','id',ssid,'ifname',iface):
        if await connected(iface,ssid):
            return True
    args=['nmcli','--wait','25','device','wifi','connect',ssid,'ifname',iface]
    if config.get('wifi_password'):
        args+=['password',config['wifi_password']]
    return await command(*args) or await connected(iface,ssid)


def needs_setup(config):
    return not config.get('wifi_ssid') or (
        not config.get('keys') and not config.get('local_boot',False))

def has_station(iface):
    try:
        result=subprocess.run(['iw','dev',iface,'station','dump'],capture_output=True,timeout=2)
        return result.returncode==0 and any(line.startswith(b'Station ') for line in result.stdout.splitlines())
    except (OSError,subprocess.TimeoutExpired):
        return False


async def watch_setup(state,iface,wifi):
    # The portal normally opens through the system's captive network probe.
    # After association, offer its URL directly if that prompt was dismissed.
    portal=qr_matrix('http://192.168.77.1/')
    while True:
        await asyncio.sleep(1)
        joined=await asyncio.to_thread(has_station,iface)
        state['wifi_qr']=portal if joined else wifi


class App:
    def __init__(self,store):
        self.store=store;self.state={'face':'idle','muted':False};self.live=None;self.server=None;self.dns=None;self.ap=None;self.iface=None;self.lock=asyncio.Lock();self.state['voice_envelope']=Envelope();self.alarms=Alarms(store,self.state);self.state['music']=Music(store);self.runner=Runner(store,self.state,Local(store,self.state))
        self.state['request_stop']=self.request_stop
        self.setup_display=None

    def request_stop(self):
        owner=self.live
        if owner and not owner.done():
            asyncio.create_task(self.action(3,voice_owner=owner))

    def prepare_code(self):
        code=secrets.token_hex(5)
        path=self.store.path/'k1.code'
        with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600),'w') as out:
            out.write(code+'\n')
        self.store.ap_password=code

    async def stop(self):
        self.state.pop("wifi_qr",None)
        if self.setup_display:
            self.setup_display.cancel()
            await asyncio.gather(self.setup_display,return_exceptions=True)
            self.setup_display=None
        if self.live:
            self.live.cancel();await asyncio.gather(self.live,return_exceptions=True);self.live=None
        if self.server:await asyncio.to_thread(self.server.shutdown);self.server.server_close();self.server=None
        for p in (self.dns,self.ap):
            if p and p.returncode is None:p.terminate();await p.wait()
        self.dns=self.ap=None
        if self.iface:
            self.prepare_code()
            await command('ip','addr','del','192.168.77.1/24','dev',self.iface)
            await command('nmcli','device','set',self.iface,'managed','yes');self.iface=None
    async def action(self,k,manual=True,voice_owner=None):
        async with self.lock:
            if voice_owner is not None and (voice_owner is not self.live or self.server):return
            music=self.state['music']
            if manual and not self.server and k in (1,2) and (music.playing or music.tuning):
                if music.playing:await music.change_volume(-10 if k==1 else 10)
                return
            if k==3:
                state=self.state
                player=state.get('speech_player')
                busy=(state.get('face') not in ('idle','sleep','muted') or
                      any(state.get(key) for key in ('manual_wake','manual_active',
                          'conversation_active','onboarding','alarm_active','scenario_active')) or
                      state['music'].playing or (player is not None and player.returncode is None))
                if voice_owner is None and not self.server and not busy and not state.get('muted'):
                    state['manual_wake']=True
                    if not self.live or self.live.done():
                        self.live=asyncio.create_task(Live(self.store,state).run())
                    log.info('K3 : ouverture de conversation')
                    return
                music.offers.clear()
                self.state['manual_wake']=False;self.state.pop('pending_prompt',None);self.state.pop('speaker_handoff',None);self.state.pop('room',None)
                if self.state.get('alarm_active'):self.alarms.stop()
                # Kill the active PCM player before waiting for session cleanup.
                if player and player.returncode is None:
                    with contextlib.suppress(ProcessLookupError):player.kill()
                self.state['voice_envelope'].clear()
                if self.server:return
                log.info('K3 : retour en veille')
                if self.live:
                    self.live.cancel();await asyncio.gather(self.live,return_exceptions=True);self.live=None
                await self.state['music'].stop()
                # Session teardown may have queued another prompt during cancellation.
                for field in ('pending_prompt','speaker_handoff','spoken_language','greet_on_connect','manual_active'):
                    self.state.pop(field,None)
                self.state['muted']=False;self.state['conversation_active']=False;self.state['face']='sleep'
                self.live=asyncio.create_task(Live(self.store,self.state).run())
                return
            if k==2 and self.live and not self.live.done() and not self.server:
                if manual and not self.state.get('conversation_active') and not self.state.get('onboarding'):self.state['manual_wake']=True
                return
            await self.stop();await self.state['music'].stop();self.state.pop('pending_prompt',None);self.state.pop('speaker_handoff',None);self.state.pop('room',None);c=self.store.config;iface=c['interface']
            if not re.fullmatch(r'[a-zA-Z0-9_.-]{1,15}',iface):self.state['face']='error';return
            if k==1:
                self.state['face']='think';self.iface=iface;self.state['manual_wake']=False
                self.state['open_hotspot']=c.get('open_hotspot',True)
                # The dedicated interface is taken offline only during setup.
                await command('nmcli','device','disconnect',iface);await command('nmcli','device','set',iface,'managed','no')
                await command('ip','link','set',iface,'up');await command('ip','addr','add','192.168.77.1/24','dev',iface)
                conf=self.store.path/'hostapd.conf'
                ap_config=f'interface={iface}\ndriver=nl80211\nssid=MANU-SETUP\nhw_mode=g\nchannel=6\nap_isolate=1\n'
                if not c.get('open_hotspot',True):ap_config+=f'wpa=2\nwpa_key_mgmt=WPA-PSK\nrsn_pairwise=CCMP\nwpa_passphrase={self.store.ap_password}\n'
                conf.write_text(ap_config);os.chmod(conf,0o600)
                try:
                    self.ap=await asyncio.create_subprocess_exec('hostapd',str(conf),stdout=asyncio.subprocess.DEVNULL,stderr=asyncio.subprocess.DEVNULL)
                    await asyncio.sleep(2)
                    if self.ap.returncode is not None:raise RuntimeError('AP')
                    self.dns=await asyncio.create_subprocess_exec('dnsmasq','--no-daemon','--conf-file=/dev/null','--bind-interfaces',f'--interface={iface}','--listen-address=192.168.77.1','--dhcp-range=192.168.77.10,192.168.77.100,255.255.255.0,1h','--address=/#/192.168.77.1','--no-resolv','--dhcp-option=3,192.168.77.1','--dhcp-option=6,192.168.77.1',stdout=asyncio.subprocess.DEVNULL,stderr=asyncio.subprocess.DEVNULL)
                    await asyncio.sleep(.5)
                    if self.dns.returncode is not None:raise RuntimeError('DNS')
                    self.server=create_portal(self.store,self.state,direct=self.state['open_hotspot']);self.state['face']='setup'
                    try:
                        self.state['wifi_qr']=setup_qr(None if self.state['open_hotspot'] else self.store.ap_password)
                        self.setup_display=asyncio.create_task(watch_setup(self.state,iface,self.state['wifi_qr']))
                    except (ImportError,ValueError):
                        log.warning('QR indisponible, connexion manuelle à MANU-SETUP')
                except Exception:log.error('Hotspot indisponible (AP/DNS/port 80)');await self.stop();self.state['face']='error'
            elif k==2:
                self.state['face']='think'
                if not await join_wifi(iface,c):
                    self.state['message']='Wi-Fi indisponible : K1 pour corriger'
                    log.warning('Wi-Fi indisponible : mode local actif')
                self.state['manual_wake']=manual;self.state['muted']=False
                self.live=asyncio.create_task(Live(self.store,self.state).run())
async def main():
    parser=argparse.ArgumentParser();parser.add_argument('--data',default='/var/lib/manu');parser.add_argument('--demo',action='store_true');args=parser.parse_args();store=Store(args.data);app=App(store);loop=asyncio.get_running_loop()
    if args.demo:
        print('Portail de test : http://127.0.0.1:8080 ; code :',store.ap_password,flush=True);app.server=create_portal(store,app.state,'127.0.0.1',8080)
    else:
        app.prepare_code()
        threading.Thread(target=eyes,args=(app.state,store.config),daemon=True).start()
        threading.Thread(target=buttons,args=(store.config['gpio'],lambda k:loop.call_soon_threadsafe(lambda:asyncio.create_task(app.action(k))),store.config.get('gpio_active_low',False)),daemon=True).start()
        for sig,k in [(signal.SIGUSR1,1),(signal.SIGUSR2,2),(signal.SIGALRM,3)]:loop.add_signal_handler(sig,lambda k=k:asyncio.create_task(app.action(k)))
        if needs_setup(store.config):await app.action(1)
        else:await app.action(2,manual=False)
    alarm_task=None if args.demo else asyncio.create_task(app.alarms.run(app.runner))
    done=asyncio.Event()
    if os.name!='nt':
        for sig in (signal.SIGTERM,signal.SIGINT):
            loop.add_signal_handler(sig,done.set)
    try:await done.wait()
    finally:
        if alarm_task:
            alarm_task.cancel();await asyncio.gather(alarm_task,return_exceptions=True)
        await app.stop();await app.state['music'].stop()
if __name__=='__main__':logging.basicConfig(level=logging.INFO);asyncio.run(main())

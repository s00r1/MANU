import asyncio, os, logging, threading, signal, subprocess, contextlib, argparse, re, secrets
from .core import Store
from .hotspot import radio_ready,portal_ready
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
    if await command(*args) or await connected(iface,ssid):
        return True
    # Returning from AP mode can invalidate the scan cache, especially on
    # 5 GHz networks. Give NetworkManager a fresh scan and the saved profile.
    await command('nmcli','--wait','8','device','wifi','rescan','ifname',iface)
    await command('nmcli','--wait','18','connection','up','id',ssid,'ifname',iface)
    return await connected(iface,ssid)


def needs_setup(config):
    return not config.get('wifi_ssid') or (
        not config.get('keys') and not config.get('local_boot',False))

def has_station(iface):
    try:
        result=subprocess.run(['iw','dev',iface,'station','dump'],capture_output=True,timeout=2)
        return result.returncode==0 and any(line.startswith(b'Station ') for line in result.stdout.splitlines())
    except (OSError,subprocess.TimeoutExpired):
        return False


async def watch_setup(state,iface,wifi,app=None,channel=6):
    portal=qr_matrix('http://192.168.77.1/') if wifi else None
    failures=0
    while True:
        await asyncio.sleep(1)
        if app and not await app.setup_healthy(iface,channel):
            state.pop('wifi_qr',None)
            state['face']='think'
            failures+=1
            if failures>=2:
                log.warning('K1 : perte du point d’accès, relance')
                # The action checks ownership under its lock. An intervening
                # K2 must never reopen the access point.
                asyncio.create_task(app.action(1,setup_owner=asyncio.current_task()))
                return
            continue
        failures=0
        state['face']='setup'
        if wifi:
            joined=await asyncio.to_thread(has_station,iface)
            state['wifi_qr']=portal if joined else wifi


class App:
    def __init__(self,store):
        self.store=store;self.state={'face':'idle','muted':False};self.live=None;self.server=None;self.dns=None;self.ap=None;self.iface=None;self.lock=asyncio.Lock();self.state['voice_envelope']=Envelope();self.alarms=Alarms(store,self.state);self.state['music']=Music(store);self.runner=Runner(store,self.state,Local(store,self.state))
        self.state['request_stop']=self.request_stop
        self.setup_display=None
        self.setup_channel=0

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

    async def stop(self,keep_iface=False):
        self.state.pop("wifi_qr",None)
        if self.setup_display:
            self.setup_display.cancel()
            await asyncio.gather(self.setup_display,return_exceptions=True)
            self.setup_display=None
        if self.live:
            self.live.cancel();await asyncio.gather(self.live,return_exceptions=True);self.live=None
        if self.server:await asyncio.to_thread(self.server.shutdown);self.server.server_close();self.server=None
        for p in (self.dns,self.ap):
            if p and p.returncode is None:
                with contextlib.suppress(ProcessLookupError):p.terminate()
                try:await asyncio.wait_for(p.wait(),3)
                except asyncio.TimeoutError:
                    with contextlib.suppress(ProcessLookupError):p.kill()
                    await p.wait()
        self.dns=self.ap=None
        if self.iface:
            self.prepare_code()
            await command('ip','addr','del','192.168.77.1/24','dev',self.iface)
            if not keep_iface:
                await command('nmcli','device','set',self.iface,'managed','yes')
                self.iface=None
    async def setup_healthy(self,iface,channel):
        if not self.ap or self.ap.returncode is not None:return False
        if not self.dns or self.dns.returncode is not None or not self.server:return False
        return (await asyncio.to_thread(radio_ready,iface,channel) and
                await asyncio.to_thread(portal_ready))

    async def start_setup(self,iface,c,channel):
        self.state['face']='think'
        self.iface=iface
        self.state['manual_wake']=False
        self.state['open_hotspot']=c.get('open_hotspot',True)
        # A disconnect is allowed to fail when the station was already offline.
        await command('nmcli','--wait','5','device','disconnect',iface)
        if not await command('nmcli','device','set',iface,'managed','no'):
            raise RuntimeError('NetworkManager')
        if not await command('ip','link','set',iface,'up'):
            raise RuntimeError('interface')
        if not await command('ip','addr','replace','192.168.77.1/24','dev',iface):
            raise RuntimeError('adresse du portail')
        conf=self.store.path/'hostapd.conf'
        ap_config=(f'interface={iface}\ndriver=nl80211\nctrl_interface=/run/hostapd\n'
                   f'ssid=MANU-SETUP\nignore_broadcast_ssid=0\nhw_mode=g\nchannel={channel}\nap_isolate=1\n')
        if not self.state['open_hotspot']:
            ap_config+=f'wpa=2\nwpa_key_mgmt=WPA-PSK\nrsn_pairwise=CCMP\nwpa_passphrase={self.store.ap_password}\n'
        conf.write_text(ap_config)
        os.chmod(conf,0o600)
        quiet=dict(stdout=asyncio.subprocess.DEVNULL,stderr=asyncio.subprocess.DEVNULL)
        self.ap=await asyncio.create_subprocess_exec('hostapd',str(conf),**quiet)
        for _ in range(12):
            await asyncio.sleep(.35)
            if self.ap.returncode is not None:raise RuntimeError('hostapd')
            if await asyncio.to_thread(radio_ready,iface,channel):break
        else:raise RuntimeError('radio inactive')
        self.dns=await asyncio.create_subprocess_exec(
            'dnsmasq','--no-daemon','--conf-file=/dev/null','--bind-interfaces',f'--interface={iface}',
            '--listen-address=192.168.77.1','--dhcp-range=192.168.77.10,192.168.77.100,255.255.255.0,1h',
            '--address=/#/192.168.77.1','--no-resolv','--dhcp-option=3,192.168.77.1',
            '--dhcp-option=6,192.168.77.1',**quiet)
        self.server=create_portal(self.store,self.state,direct=self.state['open_hotspot'])
        for _ in range(6):
            await asyncio.sleep(.3)
            if self.dns.returncode is not None:raise RuntimeError('dnsmasq')
            if await self.setup_healthy(iface,channel):break
        else:raise RuntimeError('portail indisponible')
        self.state['face']='setup'
        log.info('K1 : MANU-SETUP prêt sur le canal %d, DNS et portail disponibles',channel)
        try:
            wifi=setup_qr(None if self.state['open_hotspot'] else self.store.ap_password)
            self.state['wifi_qr']=wifi
        except (ImportError,ValueError):
            wifi=None
            log.warning('QR indisponible, connexion manuelle à MANU-SETUP')
        self.setup_display=asyncio.create_task(watch_setup(self.state,iface,wifi,self,channel))

    async def action(self,k,manual=True,voice_owner=None,setup_owner=None):
        async with self.lock:
            if setup_owner is not None and setup_owner is not self.setup_display:return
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
                      state['music'].playing or state['music'].tuning or (player is not None and player.returncode is None))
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
                if manual and not self.state.get('conversation_active') and not self.state.get('onboarding'):
                    c=self.store.config
                    if c.get('wifi_ssid') and not await connected(c['interface'],c['wifi_ssid']):
                        await join_wifi(c['interface'],c)
                    self.state['manual_wake']=True
                return
            c=self.store.config
            iface=c['interface']
            if not re.fullmatch(r'[a-zA-Z0-9_.-]{1,15}',iface):self.state['face']='error';return
            restart=k==1 and self.iface==iface
            await self.stop(keep_iface=restart)
            await self.state['music'].stop()
            self.state.pop('pending_prompt',None)
            self.state.pop('speaker_handoff',None)
            self.state.pop('room',None)
            if k==1:
                channels=(6,1,11)
                if restart:self.setup_channel=(self.setup_channel+1)%len(channels)
                else:self.setup_channel=0
                for attempt in range(2):
                    channel=channels[self.setup_channel]
                    try:
                        await self.start_setup(iface,c,channel)
                        return
                    except Exception as exc:
                        # No failure in a readiness probe may strand the dongle
                        # outside NetworkManager's control.
                        log.error('K1 : hotspot indisponible sur le canal %d (%s)',channel,exc)
                        await self.stop(keep_iface=attempt==0)
                        self.setup_channel=(self.setup_channel+1)%len(channels)
                self.state['face']='error'
                if not needs_setup(c):
                    await join_wifi(iface,c)
                    self.live=asyncio.create_task(Live(self.store,self.state).run())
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

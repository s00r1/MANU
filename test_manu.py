import tempfile, unittest, urllib.request, urllib.parse, http.cookiejar, re, asyncio
from pathlib import Path
from unittest.mock import AsyncMock, patch
from manu.core import Store,KeyPool
from manu.local import matches,identify,Music,normalize
from manu.portal import create_portal
from manu.live import Live
from manu.audio import gain, level, devices, test_audio
class Test(unittest.TestCase):
    def test_pcm_gain(self):
        import struct
        raw=struct.pack('<hhhh',1000,-1000,25000,-25000)
        self.assertEqual(struct.unpack('<hhhh',gain(raw,200)),(2000,-2000,32767,-32768))
        self.assertEqual(gain(raw,0),b'\0'*8)
        self.assertEqual(gain(struct.pack('<h',100),100,1),b'\0'*2)
        self.assertEqual(level(struct.pack('<h',16384)),50)
    def test_audio_devices(self):
        import subprocess
        result=subprocess.CompletedProcess([],0,'default\n    Default device\nplughw:CARD=USB,DEV=0\n    USB audio\nnull\n','')
        with patch('manu.audio.subprocess.run',return_value=result):self.assertEqual(devices('arecord'),['default','plughw:CARD=USB,DEV=0'])
    def test_audio_portal(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);server=create_portal(s,{},'127.0.0.1',0);url=f'http://127.0.0.1:{server.server_port}'
            client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            def post(path,data):return client.open(url+path,urllib.parse.urlencode(data).encode()).read().decode()
            try:
                with self.assertRaises(urllib.error.HTTPError) as err:post('/audio-test',{'kind':'mic'})
                self.assertEqual(err.exception.code,403)
                post('/login',{'password':s.ap_password});page=client.open(url).read().decode();csrf=re.search('name="csrf" value="([^"]+)"',page)[1]
                self.assertIn('Tester le micro',page)
                with patch('manu.portal.test_audio',return_value='OK') as mock:
                    self.assertEqual(post('/audio-test',{'csrf':csrf,'kind':'speaker','volume':'35'}),'OK');self.assertEqual(mock.call_args.args[1]['volume'],35);self.assertEqual(s.config['volume'],70)
                post('/save',{'csrf':csrf,'selected_profile':'invité','mic_gain':'150','noise_gate':'999','music_volume':'-5','volume':'30'})
                self.assertEqual((s.config['mic_gain'],s.config['noise_gate'],s.config['music_volume'],s.config['volume']),(150,20,0,30))
                self.assertEqual(Store(d).config['mic_gain'],150)
            finally:server.shutdown();server.server_close()
    def test_pool(self):
        t=[0];p=KeyPool(['a','b','a'],lambda:t[0]);self.assertEqual(p.choose(),'a');p.cool('a',30);self.assertEqual(p.choose(),'b');p.cool('b',50);self.assertIsNone(p.choose());t[0]=31;self.assertEqual(p.choose(),'a');p.disable('a');self.assertIsNone(p.choose())
    def test_memory(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.add('alice','utilisateur','j’aime le jazz');s.add('bob','utilisateur','je préfère le rock');s.config['keys']=['a','b'];s.save();s=Store(d);self.assertIn('jazz',s.prompt('alice'));self.assertNotIn('rock',s.prompt('alice'));self.assertEqual(s.config['keys'],['a','b']);s.clear('alice');self.assertEqual(s.history('alice'),[])
    def test_guest_private(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.add('invité','utilisateur','privé');s.remember('invité','Je préfère le rock');self.assertEqual(s.history('invité'),[]);self.assertNotIn('rock',s.prompt('invité'))
    def test_preferences(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.remember('alice','Je préfère le jazz');s.remember('alice','Je préfère le jazz');self.assertEqual(s.config['profiles']['alice']['preferences'],'Je préfère le jazz');self.assertIn('jazz',Store(d).prompt('alice'))
    def test_wake(self):
        self.assertTrue(matches('Salut MANU !','salut manu'));self.assertTrue(matches('ta gueule wesh !','ta gueule wesh'));self.assertFalse(matches('manuscrit','manu'));self.assertFalse(matches('test',''))
    def test_identification(self):
        p={'Alice':{'voice_consent':True,'voiceprints':[[1.,0.]]},'Bob':{'voice_consent':True,'voiceprints':[[0.,1.]]},'C':{'voice_consent':False,'voiceprints':[[-1.,0.]]}}
        self.assertEqual(identify(p,[1,.01]),'Alice');self.assertEqual(identify(p,[.01,1]),'Bob');self.assertEqual(identify(p,[1,1]),'invité');self.assertEqual(identify(p,[-1,0]),'invité');self.assertEqual(identify(p,None),'invité')
    def test_defaults_independent(self):
        with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as b:
            Store(a).config['profiles']['test']={};self.assertNotIn('test',Store(b).config['profiles'])
    def test_portal(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['profiles']['Alice']={'style':'','tone':'','preferences':''};s.config['keys']=['fake-secret-key'];s.config['wifi_password']='fake-secret-wifi';s.add('Alice','utilisateur','un test');server=create_portal(s,{},'127.0.0.1',0);url=f'http://127.0.0.1:{server.server_port}'
            client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            def post(path,data):return client.open(url+path,urllib.parse.urlencode(data).encode()).read().decode()
            try:
                self.assertIn('code affiché',client.open(url).read().decode());post('/login',{'password':s.ap_password});page=client.open(url+'/?profile=Alice').read().decode();self.assertIn('un test',page);self.assertNotIn('fake-secret-key',page);self.assertNotIn('fake-secret-wifi',page);csrf=re.search('name="csrf" value="([^"]+)"',page)[1];post('/save',{'csrf':csrf,'selected_profile':'Alice','voice_consent':'on','enroll':'on','profile_voice':'Puck','preferences':'jazz','wake_phrase':'salut manu','idle_seconds':'90','stations':'Jazz | https://example.com/radio'});self.assertEqual(s.config['enroll_profile'],'Alice');self.assertEqual(s.config['idle_seconds'],90);self.assertEqual(s.config['stations']['Jazz'],'https://example.com/radio');self.assertEqual(s.config['keys'],['fake-secret-key']);self.assertEqual(s.config['profiles']['Alice']['voice'],'Puck')
            finally:server.shutdown();server.server_close()
class AsyncTests(unittest.IsolatedAsyncioTestCase):
    async def test_music(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);m=Music(s);s.config['stations']={'Jazz':'https://example.com/jazz','invalid':'file:///etc/passwd'};self.assertNotIn('invalid',m.catalog());(Path(d)/'music'/'chanson.mp3').touch();self.assertIn('chanson',m.catalog());m.play=AsyncMock(return_value=True);m.stop=AsyncMock();self.assertEqual(await m.command('joue la radio jazz'),'playing');m.play.assert_awaited_with('jazz');self.assertEqual(await m.command('arrête la musique'),'stopped');m.stop.assert_awaited_once()
    async def test_failover_context(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['keys']=['a','b'];s.add('Alice','utilisateur','je préfère le jazz');state={};live=Live(s,state);calls=[]
            async def session(key,profile,local):
                calls.append((key,profile,s.prompt(profile)))
                if key=='a':raise RuntimeError('RESOURCE_EXHAUSTED')
                raise asyncio.CancelledError()
            live.session=session
            with patch('manu.live.Local') as local:
                local.return_value.wait=AsyncMock(return_value='Alice');local.return_value.music.stop=AsyncMock()
                with self.assertRaises(asyncio.CancelledError):await live.run()
            self.assertEqual([x[0] for x in calls],['a','b']);self.assertEqual(calls[0][1:],calls[1][1:]);self.assertIn('jazz',calls[1][2])
class AlarmFaceTests(unittest.TestCase):
    def test_alarm_persistent_and_snooze(self):
        from manu.alarms import Alarms
        import datetime as dt
        with tempfile.TemporaryDirectory() as d:
            now=[dt.datetime(2026,12,14,20,tzinfo=dt.timezone.utc).timestamp()];state={};s=Store(d);a=Alarms(s,state,lambda:now[0])
            info=a.create('Alice','Cuisine',seconds=90);self.assertEqual(a.list('Bob'),[])
            b=Alarms(Store(d),state,lambda:now[0]);self.assertEqual(b.list('Alice')[0]['id'],info['id'])
            now[0]+=89;self.assertEqual(b.tick(),[]);now[0]+=1;self.assertEqual(b.tick()[0]['label'],'Cuisine');self.assertTrue(state['alarm_active'])
            self.assertIn('5 minutes',b.stop(5));self.assertFalse(state['alarm_active']);now[0]+=299;self.assertEqual(b.tick(),[]);now[0]+=1;self.assertTrue(b.tick());b.stop();self.assertEqual(b.list(),[])
    def test_daily_and_dst(self):
        from manu.alarms import Alarms, local_timestamp, next_daily
        import datetime as dt
        with tempfile.TemporaryDirectory() as d:
            now=[dt.datetime(2026,12,14,20,tzinfo=dt.timezone.utc).timestamp()];a=Alarms(Store(d),{},lambda:now[0]);i=a.create('Alice','Réveil',hour=7,minute=30,daily=True);now[0]=i['due'];self.assertEqual(a.tick()[0]['id'],i['id']);a.stop();self.assertEqual(a.list()[0]['due'],i['due']+86400)
        with self.assertRaises(ValueError):local_timestamp(dt.datetime(2027,3,28,2,30),'Europe/Paris')
        stamp=dt.datetime(2027,3,27,10,tzinfo=dt.timezone.utc).timestamp();self.assertEqual(dt.datetime.fromtimestamp(next_daily(2,30,'Europe/Paris',stamp),dt.timezone.utc).day,29)
    def test_french_alarm_commands(self):
        from manu.alarms import Alarms
        import datetime as dt
        with tempfile.TemporaryDirectory() as d:
            now=dt.datetime(2026,12,14,20,tzinfo=dt.timezone.utc).timestamp();a=Alarms(Store(d),clock=lambda:now)
            for sentence,secs in [('Réveille-moi dans vingt minutes',1200),('minuteur de deux heures et cinq minutes',7500),('rappelle-moi de sortir le gâteau dans quinze minutes',900)]:
                result=a.voice(sentence,'Alice');self.assertTrue(result['ok'],sentence);self.assertEqual(result['due']-now,secs)
            self.assertTrue(any('gateau' in row['label'] for row in a.list('Alice')))
            r=a.voice('réveille moi demain à sept heures trente','Alice');self.assertTrue(r['ok']);self.assertIn('15/12/2026 à 07:30',r['message'])
            r=a.voice('réveille-moi à sept heures tous les jours','Alice');self.assertTrue(r['ok']);self.assertIn('tous les jours',r['message'])
            self.assertIn('21 h 00',a.voice('quelle heure est-il','Alice')['message'])
            self.assertIsNone(a.voice('bonjour comment vas tu','Alice'))
    def test_alarm_invalid_and_profile(self):
        from manu.alarms import Alarms
        with tempfile.TemporaryDirectory() as d:
            a=Alarms(Store(d));self.assertFalse(a.act('A',{'action':'set_relative','seconds':-3})['ok']);self.assertFalse(a.act('A',{'action':'set_absolute','hour':25})['ok']);i=a.create('A','privé',seconds=60);self.assertFalse(a.act('B',{'action':'cancel','alarm_id':i['id']})['ok']);self.assertNotIn('privé',a.act('B',{'action':'list'})['message']);self.assertTrue(a.act('A',{'action':'cancel','alarm_id':i['id']})['ok'])
    def test_pcm_envelope_and_face(self):
        from manu.face import Envelope,Face,expression
        from array import array
        import random
        env=Envelope();env.push(array('h',[12000]*480+[0]*480).tobytes(),now=10);self.assertGreater(env.sample(10.065),.5);self.assertEqual(env.sample(10.085),0);env.clear();self.assertEqual(env.sample(10.07),0)
        a=Face(random.Random(4));b=Face(random.Random(4))
        for i in range(60):
            f=a.update(i*.04,'talk',level=1);g=b.update(i*.04,'talk',level=0)
        self.assertGreater(f['right_h'],g['right_h']);f=a.update(2.5,'talk','wink');self.assertLess(f['left_h'],f['right_h']);self.assertTrue(expression({},'happy')['ok']);self.assertFalse(expression({},'invalid')['ok'])
    def test_clock_face_portal(self):
        from manu.alarms import Alarms
        import datetime as dt
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);state={};server=create_portal(s,state,'127.0.0.1',0);url=f'http://127.0.0.1:{server.server_port}';client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            def post(path,data):return client.open(url+path,urllib.parse.urlencode(data).encode()).read().decode()
            try:
                post('/login',{'password':s.ap_password});page=client.open(url).read().decode();csrf=re.search('name="csrf" value="([^"]+)"',page)[1];self.assertIn('Heure, réveils et rappels',page);self.assertIn('Tester sur l’OLED',page)
                post('/face-preview',{'csrf':csrf,'eye_speed':'999','expression':'wink'});self.assertEqual(state['face_preview_config']['eye_speed'],200);self.assertEqual(state['face_preview_emotion'],'wink');self.assertEqual(s.config['eye_speed'],100)
                tomorrow=(dt.datetime.now()+dt.timedelta(days=2)).date().isoformat()+'T08:30';post('/save',{'csrf':csrf,'selected_profile':'invité','timezone':'Europe/Paris','clock_mode':'auto','alarm_at':tomorrow,'alarm_label':'Test','eye_speed':'120','alarm_volume':'65'})
                self.assertEqual(s.config['eye_speed'],120);self.assertEqual(s.config['alarm_volume'],65);self.assertEqual(Alarms(s).list()[0]['label'],'Test')
            finally:server.shutdown();server.server_close()
class ScenarioTests(unittest.IsolatedAsyncioTestCase):
    async def test_order_and_failure_continues(self):
        from manu.alarms import Alarms
        from manu.scenarios import Runner
        from manu.local import Local
        with tempfile.TemporaryDirectory() as d:
            now=[100000.];state={};store=Store(d);a=Alarms(store,state,lambda:now[0]);r=Runner(store,state,Local(store,state));calls=[]
            async def step(owner,action,beep):calls.append(action['kind']);return action['kind']!='weather'
            r.step=step
            q=a.voice('dans 1h15 tu me fait une alerte en me disant la météo et les infos puis en mettant la radio RTL2','Alice');self.assertTrue(q['ok']);self.assertEqual(q['due']-now[0],4500)
            b=Alarms(Store(d),state,lambda:now[0]);now[0]=q['due'];row=b.tick()[0];await b.execute(row,r)
            self.assertEqual(calls,['weather','news','music']);self.assertEqual(b.list(),[]);self.assertIn('weather: échec',b.list(active=False)[0]['result']);self.assertFalse(state['scenario_active'])
    async def test_cancel_during_step(self):
        from manu.alarms import Alarms
        from manu.scenarios import Runner
        from manu.local import Local
        with tempfile.TemporaryDirectory() as d:
            now=[100000.];state={};store=Store(d);a=Alarms(store,state,lambda:now[0]);r=Runner(store,state,Local(store,state));entered=asyncio.Event();calls=[]
            async def step(owner,action,beep):calls.append(action['kind']);entered.set();await asyncio.sleep(10);return True
            r.step=step;r.local.music.stop=AsyncMock();q=a.create('A','Test',seconds=1,actions=[{'kind':'wait','seconds':10},{'kind':'music'}]);now[0]+=1
            t=asyncio.create_task(a.execute(a.tick()[0],r));await entered.wait();a.cancel('A',q['id']);await asyncio.wait_for(t,2);self.assertEqual(calls,['wait']);self.assertFalse(state['scenario_active'])
    async def test_offline_fallback_and_music(self):
        from manu.scenarios import Runner
        from manu.local import Local
        with tempfile.TemporaryDirectory() as d:
            store=Store(d);local=Local(store,{});r=Runner(store,{},local);r.say=AsyncMock(return_value=True);local.music.stop=AsyncMock();local.music.play=AsyncMock(return_value=True);r.cloud=AsyncMock(return_value=False)
            self.assertTrue(await r.step('A',{'kind':'joke','text':'','seconds':0},AsyncMock()))
            self.assertFalse(await r.step('A',{'kind':'weather','text':'Nantes','seconds':0},AsyncMock()));r.say.assert_awaited_with('Météo vérifiée indisponible.')
            self.assertTrue(await r.step('A',{'kind':'music','text':'rtl deux','seconds':0},AsyncMock()));local.music.play.assert_awaited_with('rtl2')
    async def test_validation_and_absolute(self):
        from manu.alarms import Alarms
        from manu.scenarios import parse_lines,validate_actions
        import datetime as dt
        with tempfile.TemporaryDirectory() as d:
            now=dt.datetime(2026,12,14,20,tzinfo=dt.timezone.utc).timestamp();a=Alarms(Store(d),clock=lambda:now)
            q=a.voice('réveille moi demain à 7 heures avec la musique','A');self.assertTrue(q['ok']);self.assertIn('15/12/2026 à 07:00',q['message']);self.assertEqual(a.list()[0]['actions'][0]['kind'],'music')
            q=a.voice('dans deux heures et trente minutes raconte des conneries','A');self.assertTrue(q['ok']);self.assertEqual(q['due']-now,9000)
            self.assertIsNone(a.voice('dans 1h15 fais la météo puis envoie un email','A'))
            self.assertEqual([x['kind'] for x in parse_lines('météo | Nantes\ninfos\nradio | RTL2')],['weather','news','music'])
            for bad in ([{'kind':'shell'}],[{'kind':'wait','seconds':0}],[{'kind':'music','seconds':3601}]):
                with self.assertRaises(ValueError):validate_actions(bad)
if __name__=='__main__':unittest.main()

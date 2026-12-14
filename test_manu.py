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
if __name__=='__main__':unittest.main()

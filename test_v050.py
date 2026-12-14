import asyncio, tempfile, unittest, http.cookiejar, urllib.request, urllib.parse, re
from unittest.mock import AsyncMock, MagicMock, patch
from manu.core import Store
from manu.personality import effective, validate_personality
from manu.enrollment import extract_name, consent, voice_vector, enroll
from manu.portal import create_portal
from manu.main import App
from manu.local import Local

class Profiles(unittest.TestCase):
    def test_personality_inheritance(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['personality']={'humour':90,'register':'Banlieue / verlan'}
            s.config['profiles']['Alice']={'personality':{'humour':15,'address':'Vouvoiement'}}
            self.assertEqual(effective(s.config,'Alice')['humour'],15)
            self.assertEqual(effective(s.config,'Alice')['register'],'Banlieue / verlan')
            self.assertIn('Vouvoiement',s.prompt('Alice'))
            self.assertNotIn('Vouvoiement',s.prompt('invité'))
            self.assertEqual(validate_personality({'humour':'200','register':'incorrect'}),{'humour':100})
    def test_names_and_consent(self):
        self.assertEqual(extract_name("je m'appelle marie"),'Marie')
        self.assertEqual(extract_name('non'),'')
        self.assertTrue(consent('Oui, je suis d’accord'))
        self.assertFalse(consent('non'))
        self.assertIsNone(voice_vector({'spk':[1.,0.],'spk_frames':20}))
    def test_captive_portal_new_profile(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);server=create_portal(s,{},'127.0.0.1',0);url=f'http://127.0.0.1:{server.server_port}'
            client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            def post(path,data):return client.open(url+path,urllib.parse.urlencode(data).encode()).read().decode()
            try:
                self.assertIn('code affiché',client.open(url+'/generate_204').read().decode())
                post('/login',{'password':s.ap_password});page=client.open(url).read().decode();csrf=re.search('name="csrf" value="([^"]+)"',page)[1]
                self.assertIn('Hotspot K1 ouvert',page);self.assertIn('person_humour',page)
                post('/save',{'csrf':csrf,'selected_profile':'invité','new_profile':'Alice','profile_voice':'Puck','person_register':'Professionnel','person_humour':'15','global_humour':'80','open_hotspot':'on','auto_enroll':'on','wake_phrase':'wesh manu','sleep_phrase':'bonne nuit'})
                c=Store(d).config;self.assertEqual(c['enroll_profile'],'Alice');self.assertEqual(c['profiles']['Alice']['voice'],'Puck');self.assertEqual(c['profiles']['Alice']['personality']['humour'],15);self.assertEqual(c['personality']['humour'],80);self.assertEqual(c['wake_phrase'],'wesh manu');self.assertEqual(c['sleep_phrase'],'bonne nuit');self.assertFalse(c['profiles']['Alice']['voice_consent'])
                self.assertNotIn('personality',c['profiles']['invité'])
            finally:server.shutdown();server.server_close()

class EnrollmentAndButtons(unittest.IsolatedAsyncioTestCase):
    async def test_unknown_voice_enrollment(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);local=Local(s,{});local.say=AsyncMock(return_value=True)
            v={'text':'je parle plusieurs secondes','spk':[1.,0.1],'spk_frames':100}
            replies=[v,{'text':'je m appelle Alice'},{'text':'oui'},v,v,v]
            with patch('manu.enrollment.ask',AsyncMock(side_effect=replies)):
                self.assertEqual(await enroll(local),'Alice')
            p=Store(d).config['profiles']['Alice'];self.assertEqual(len(p['voiceprints']),3);self.assertTrue(p['voice_consent'])
            # Enrollment dialogue itself is not added to conversation history.
            self.assertEqual(s.history('Alice'),[])
    async def test_declined_consent(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);local=Local(s,{});local.say=AsyncMock(return_value=True)
            with patch('manu.enrollment.ask',AsyncMock(side_effect=[{'text':'bonjour'},{'text':'Bob'},{'text':'non'}])):
                self.assertEqual(await enroll(local),'invité')
            self.assertNotIn('Bob',s.config['profiles'])
    async def test_no_name_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['profiles']['Alice']={'voice_consent':True,'voiceprints':[[1.,0.]]}
            local=Local(s,{});local.say=AsyncMock(return_value=True)
            with patch('manu.enrollment.ask',AsyncMock(side_effect=[{'text':'bonjour','spk':[0.,1.],'spk_frames':100},{'text':'Alice'}])):
                self.assertEqual(await enroll(local),'invité')
            self.assertEqual(s.config['profiles']['Alice']['voiceprints'],[[1.,0.]])
    async def test_k2_k3(self):
        with tempfile.TemporaryDirectory() as d:
            app=App(Store(d));app.state['music'].stop=AsyncMock()
            async def waiting():await asyncio.Event().wait()
            app.live=asyncio.create_task(waiting())
            await app.action(2);self.assertTrue(app.state['manual_wake'])
            player=MagicMock();player.returncode=None;app.state['speech_player']=player
            app.state['conversation_active']=True
            with patch('manu.main.Live') as live:
                live.return_value.run.side_effect=waiting
                await app.action(3)
                player.kill.assert_called_once();self.assertFalse(app.state['manual_wake']);self.assertFalse(app.state['conversation_active']);self.assertEqual(app.state['face'],'sleep')
                app.live.cancel();await asyncio.gather(app.live,return_exceptions=True)

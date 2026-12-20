import tempfile
import unittest
from unittest.mock import patch, AsyncMock, MagicMock
from manu.main import needs_setup, connected
from manu.core import Store
from manu.local import Local


class Startup(unittest.IsolatedAsyncioTestCase):
    def test_setup_compatibility(self):
        self.assertTrue(needs_setup({}))
        self.assertTrue(needs_setup(dict(wifi_ssid='home')))
        self.assertFalse(needs_setup(dict(wifi_ssid='home', keys=['dummy'])))
        self.assertFalse(needs_setup(dict(wifi_ssid='home', local_boot=True)))
        self.assertTrue(needs_setup(dict(local_boot=True)))

    async def test_exact_ssid(self):
        proc = MagicMock(returncode=0)
        proc.communicate = AsyncMock(return_value=(b'Connected to ...\n\tSSID: home\n', None))
        with patch('asyncio.create_subprocess_exec', AsyncMock(return_value=proc)):
            self.assertTrue(await connected('wlan0', 'home'))
            self.assertFalse(await connected('wlan0', 'hom'))
            proc.returncode = 1
            self.assertFalse(await connected('wlan0', 'home'))

    async def test_manual_margin(self):
        with tempfile.TemporaryDirectory() as d:
            store = Store(d)
            store.config.update(auto_enroll=False, speaker_margin=.2)
            for name, vec in [('Alice', [1.,0.]), ('Bob',[.85,.527])]:
                store.config['profiles'][name] = dict(voice_consent=True, voiceprints=[vec])
            local = Local(store, dict(manual_wake=True, speech_engine=MagicMock()))
            sample = dict(text='bonjour', spk_frames=120, spk=[1.,0.])
            with patch('manu.enrollment.ask', AsyncMock(return_value=sample)):
                self.assertEqual(await local.wait(), 'invité')

    def test_write_failure(self):
        with tempfile.TemporaryDirectory() as d:
            s = Store(d)
            s.config['name'] = 'André'
            s.save()
            s.config['name'] = 'Changé'
            with patch('manu.core.os.fsync', side_effect=OSError):
                self.assertRaises(OSError, s.save)
            self.assertEqual(Store(d).config['name'], 'André')
            self.assertFalse(s.cfgfile.with_suffix('.tmp').exists())

    def test_streamed_memory(self):
        with tempfile.TemporaryDirectory() as d:
            s = Store(d)
            s.memory.fts = False
            s.add('Bob','utilisateur','train Paris secret')
            s.add('Alice','utilisateur','train Paris')
            s.add('Alice','utilisateur','train Lille')
            self.assertEqual(s.memory.search('Alice','Paris train',1),
                             [{'type':'utilisateur','texte':'train Paris'}])

    def test_alarm_idle_and_due(self):
        from manu.alarms import Alarms
        with tempfile.TemporaryDirectory() as d:
            state = {}
            now = [1800000000]
            a = Alarms(Store(d), state, lambda: now[0])
            a.create('Alice','Test',seconds=30)
            with patch.object(a,'list',side_effect=AssertionError):
                self.assertEqual(a.tick(),[])
            now[0] += 30
            self.assertEqual(a.tick()[0]['label'],'Test')
            self.assertTrue(state['alarm_active'])

    def test_no_sound_card(self):
        from manu.diagnostics import available
        with patch('manu.diagnostics.physical_devices',return_value={}):
            self.assertFalse(available('arecord','default'))
            self.assertFalse(available('aplay','default'))

    def test_accented_portal_input(self):
        from manu.portal import same_token
        self.assertFalse(same_token('é','e'))
        self.assertTrue(same_token('abcd','abcd'))

    def test_vosk_unrecognized_file_unchanged(self):
        import struct
        from pathlib import Path
        from scripts.vosk_arm import harden
        with tempfile.TemporaryDirectory() as d:
            file = Path(d)/'sample'
            blob = bytearray(84)
            blob[:6] = b'\x7fELF\x01\x01'
            struct.pack_into('<H',blob,18,40)
            struct.pack_into('<I',blob,28,52)
            struct.pack_into('<HH',blob,42,32,1)
            struct.pack_into('<I',blob,52,0x6474e551)
            blob[76] = 7
            file.write_bytes(blob)
            self.assertRaises(ValueError,harden,file)
            self.assertEqual(file.read_bytes(),blob)
            blob[76] = 6
            file.write_bytes(blob)
            harden(file)
            self.assertEqual(file.read_bytes(),blob)

    async def test_saved_wifi(self):
        from manu.main import join_wifi
        with patch('manu.main.connected',AsyncMock(side_effect=[False,True])), \
             patch('manu.main.command',AsyncMock(return_value=True)) as cmd:
            self.assertTrue(await join_wifi('wlan0',dict(wifi_ssid='home')))
            cmd.assert_awaited_once_with('nmcli','--wait','15','connection','up','id','home','ifname','wlan0')

    async def test_active_wifi_untouched(self):
        from manu.main import join_wifi
        with patch('manu.main.connected',AsyncMock(return_value=True)), \
             patch('manu.main.command',AsyncMock()) as cmd:
            self.assertTrue(await join_wifi('wlan0',dict(wifi_ssid='home')))
            cmd.assert_not_awaited()

    def test_wake_aliases(self):
        from manu.local import wake_match
        for key in ('wesh manu','salut manu','bonjour manu'):
            self.assertEqual(wake_match(key+' salut','Wesh Manu'),key)
        self.assertIsNone(wake_match('manuel','wesh manu'))
        self.assertIsNone(wake_match('salut manu','robot'))
        self.assertIsNone(wake_match('[unk]','wesh manu'))

    def test_pupils(self):
        from manu.face import draw_face
        draw = MagicMock()
        frame = dict(left_h=30,right_h=30,width=31,x=2,y=-1,smile=False,tilt=0)
        draw_face(draw,frame)
        self.assertEqual([c.args[0] for c in draw.ellipse.call_args_list],
                         [(36,25,48,37),(84,25,96,37)])
        draw.reset_mock()
        draw_face(draw,dict(frame,left_h=4,right_h=4))
        draw.ellipse.assert_not_called()

    async def test_mic_shutdown_drains_pipe(self):
        import asyncio
        from manu.local import terminate
        p = MagicMock(returncode=0)
        p.stdout = asyncio.StreamReader()
        p.stdout.feed_data(bytes(150000))
        p.stdout.feed_eof()
        p.wait = AsyncMock()
        await terminate(p)
        self.assertTrue(p.stdout.at_eof())

    def test_only_eyes_in_all_modes(self):
        from manu.hardware import render_eyes
        from manu.face import Face
        for mode in 'setup enroll alarm error muted sleep talk think music idle listen'.split():
            with self.subTest(mode=mode):
                pen = MagicMock()
                render_eyes(pen,Face(),dict(message='secret',alarm_active=mode=='alarm'),{},10.,mode)
                pen.text.assert_not_called()
                self.assertEqual(pen.rounded_rectangle.call_count,2)

    def test_private_setup_code(self):
        from manu.main import App
        with tempfile.TemporaryDirectory() as d:
            store=Store(d)
            app=App(store)
            app.prepare_code()
            first=store.ap_password
            self.assertEqual((store.path/'k1.code').read_text().strip(),first)
            app.prepare_code()
            self.assertNotEqual(first,store.ap_password)
            self.assertNotIn('password',app.state)

    async def test_k3_toggle(self):
        import asyncio
        from manu.main import App
        with tempfile.TemporaryDirectory() as d:
            app=App(Store(d))
            app.state['face']='sleep'
            app.live=asyncio.create_task(asyncio.sleep(60))
            old=app.live
            try:
                await app.action(3)
                self.assertTrue(app.state['manual_wake'])
                self.assertIs(app.live,old)
                with patch('manu.main.Live') as live:
                    live.return_value.run.side_effect=lambda: asyncio.sleep(60)
                    await app.action(3)
                    self.assertTrue(old.cancelled())
                    self.assertFalse(app.state['manual_wake'])
                    self.assertEqual(app.state['face'],'sleep')
            finally:
                await app.stop()

    async def test_k3_during_listening(self):
        import asyncio
        from manu.main import App
        with tempfile.TemporaryDirectory() as d:
            app=App(Store(d))
            app.state.update(face='listen',conversation_active=True)
            with patch('manu.main.Live') as live:
                live.return_value.run.side_effect=lambda: asyncio.sleep(60)
                await app.action(3)
                self.assertFalse(app.state['conversation_active'])
                self.assertFalse(app.state['manual_wake'])
                await app.stop()

    async def test_k3_keeps_setup(self):
        from manu.main import App
        with tempfile.TemporaryDirectory() as d:
            app=App(Store(d))
            app.server=MagicMock()
            app.state['face']='setup'
            await app.action(3)
            self.assertIsNone(app.live)
            self.assertFalse(app.state['manual_wake'])
            app.server.shutdown.assert_not_called()

    def test_spoken_introduction(self):
        from manu.enrollment import introduced_name
        for line in ["je m'appelle Pierre", 'je m appelle pierre', 'Je m’appel Pierre',
                     'Bonjour, je m’appelle Pierre et je joue du piano', 'Mon prénom est Pierre']:
            self.assertEqual(introduced_name(line),'Pierre')
        self.assertEqual(introduced_name('je parle plusieurs secondes'),'')

    async def test_first_introduction_and_second_wake(self):
        from manu.enrollment import enroll
        with tempfile.TemporaryDirectory() as d:
            local=Local(Store(d),{})
            local.say=AsyncMock(return_value=True)
            v=dict(spk_frames=130,spk=[1.,0.],text='bonjour manu')
            replies=[dict(text="je m’appelle pierre"),dict(text='oui'),v,v,v]
            with patch('manu.enrollment.ask',AsyncMock(side_effect=replies)) as ask:
                self.assertEqual(await enroll(local,dict(text='wesh manu')),'Pierre')
                self.assertIn('Pierre',ask.await_args_list[1].args[1])
                self.assertEqual(ask.await_count,5)
            reopened=Local(Store(d),{})
            self.assertEqual(len(reopened.store.config['profiles']['Pierre']['voiceprints']),3)
            with patch('manu.enrollment.ask',AsyncMock(return_value=v)) as ask:
                self.assertEqual(await enroll(reopened,dict(text='wesh manu')),'Pierre')
                self.assertEqual(ask.await_count,1)

    async def test_introduction_without_agreement(self):
        from manu.enrollment import enroll
        for answer in [{},dict(text='non'),dict(text='oui mais non')]:
            with tempfile.TemporaryDirectory() as d:
                local=Local(Store(d),{})
                local.say=AsyncMock(return_value=True)
                with patch('manu.enrollment.ask',AsyncMock(side_effect=[dict(text='Pierre'),answer])):
                    self.assertEqual(await enroll(local),'invité')
                self.assertNotIn('Pierre',Store(d).config['profiles'])
                local.say.assert_awaited()

    async def test_short_samples_do_not_save(self):
        from manu.enrollment import enroll
        with tempfile.TemporaryDirectory() as d:
            local=Local(Store(d),{})
            local.say=AsyncMock(return_value=True)
            v=dict(spk_frames=15,spk=[1.,0.])
            with patch('manu.enrollment.ask',AsyncMock(side_effect=[dict(text='Pierre'),dict(text='oui'),v,v])):
                self.assertEqual(await enroll(local),'invité')
            self.assertNotIn('Pierre',Store(d).config['profiles'])
            self.assertIn('non enregistré',local.say.await_args.args[0])

    @patch("manu.main.radio_ready",return_value=True)
    @patch("manu.main.portal_ready",return_value=True)
    async def test_open_k1_request(self,portal,radio):
        import asyncio
        import http.client
        import re
        import urllib.parse
        from manu.portal import create_portal
        from manu.main import App
        with tempfile.TemporaryDirectory() as d:
            store=Store(d)
            app=App(store)
            with patch('manu.main.command',AsyncMock(return_value=True)), patch('manu.main.asyncio.sleep',AsyncMock()), patch('manu.main.asyncio.create_subprocess_exec',AsyncMock(return_value=MagicMock(returncode=None))), patch('manu.main.create_portal') as start:
                await app.action(1)
                self.assertTrue(start.call_args.kwargs['direct'])
                self.assertNotIn('wpa_passphrase', (store.path/'hostapd.conf').read_text())
            server=create_portal(store,app.state,'127.0.0.1',0,direct=True)
            def request(path,method='GET',fields=None,headers=None):
                conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=15)
                try:
                    conn.request(method,path,urllib.parse.urlencode(fields) if fields else None,headers or {})
                    reply=conn.getresponse()
                    return reply.status,reply.getheader('Location'),reply.read().decode()
                finally:
                    conn.close()
            try:
                for path in ['/generate_204','/hotspot-detect.html','/connecttest.txt','/login','/canonical.html']:
                    status,loc,_=await asyncio.to_thread(request,path)
                    self.assertEqual((status,loc),(302,f'http://127.0.0.1:{server.server_port}/'))
                self.assertEqual(request('/',headers={'Host':'captive.apple.com'})[0],302)
                self.assertEqual(request('/generate_204','HEAD')[0],302)
                status,_,page=await asyncio.to_thread(request,'/')
                self.assertEqual(status,200)
                self.assertIn('action="/api/settings"',page)
                self.assertNotIn('name="clear_history"',page)
                status,_,advanced=await asyncio.to_thread(request,'/advanced')
                self.assertIn('action="/save"',advanced)
                self.assertNotIn('action="/login"',page)
                token=re.search('name="csrf" value="([^"]+)"',page)[1]
                status,_,res=await asyncio.to_thread(request,'/save','POST',dict(csrf=token,open_hotspot='on',name='ManuTest'))
                self.assertEqual(status,200)
                self.assertEqual(Store(d).config['name'],'ManuTest')
            finally:
                await asyncio.to_thread(server.shutdown)
                server.server_close()

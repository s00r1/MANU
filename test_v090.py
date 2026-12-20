import json
import tempfile
import unittest
from unittest.mock import AsyncMock, MagicMock, patch
from manu.endpoint import Endpoint, split_cue
from manu.core import Store
from manu.local import Local
from manu.voice import phrases

sound = b'\x20\x04'*1600
silence = bytes(3200)


class EndTests(unittest.TestCase):
    def setUp(self):
        self.end = Endpoint()
        self.r = MagicMock()
        self.r.AcceptWaveform.return_value = False
        self.r.PartialResult.return_value = '{"partial":"bonjour"}'
        self.r.FinalResult.return_value = '{"text":"bonjour","spk_frames":105}'

    def test_adaptive_delay(self):
        self.assertEqual(self.end.delay(),10)
        self.end.partial='je voudrais une'
        self.assertEqual(self.end.delay(),16)
        self.end.partial='paris réponds'
        self.assertEqual(self.end.delay(),2)

    def test_auto(self):
        for frame in [sound]*10+[silence]*4+[sound]+[silence]*14:
            self.assertIsNone(self.end.decode(self.r,frame))
        self.assertEqual(self.end.decode(self.r,silence)['text'],'bonjour')
        self.assertFalse(self.end.active)

    def test_push(self):
        self.r.PartialResult.return_value = json.dumps({'partial':'bonjour réponds'})
        self.r.FinalResult.return_value = json.dumps({'text':'bonjour répond','spk_frames':105})
        for frame in [sound,silence]:
            self.assertIsNone(self.end.decode(self.r,frame))
        self.assertEqual(self.end.decode(self.r,silence),dict(text='bonjour',forced=True,spk_frames=105))

    def test_context(self):
        for phrase in ('qui répond','il répond','réponds à ma question','pourquoi personne ne répond'):
            self.assertEqual(split_cue(phrase),(phrase,False))
        self.assertEqual(split_cue('Paris, REPONDS !'),('Paris',True))
        self.assertEqual(split_cue('répond'),('',True))

    def test_silence(self):
        for i in range(100):
            self.assertIsNone(self.end.decode(self.r,silence))
        self.r.AcceptWaveform.assert_not_called()
        self.end.decode(self.r,sound)
        self.r.AcceptWaveform.assert_called_once_with(silence*3+sound)


class VoiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_no_robot(self):
        with tempfile.TemporaryDirectory() as d:
            local=Local(Store(d),{})
            local.store.config.update(keys=['fake'],voice='Kore')
            with patch('manu.scenarios.Runner.cloud',AsyncMock(return_value=False)) as cloud, patch('asyncio.create_subprocess_exec') as proc:
                self.assertFalse(await local.say(phrases['puck1']))
                cloud.assert_awaited_once()
                local.store.config['keys']=[]
                self.assertFalse(await local.say('hors ligne'))
                proc.assert_not_called()

    async def test_interrupt(self):
        import asyncio,sys,types,base64
        from manu.live import Live
        from manu.local import Speech
        for speaking in (True,False):
            with tempfile.TemporaryDirectory() as d:
                state={'pending_prompt':'parle'}
                store=Store(d)
                local=Local(store,state)
                local.speech=MagicMock(spec=Speech)
                live=Live(store,state)
                mic=MagicMock(returncode=0)
                mic.wait=AsyncMock()
                async def read(n):
                    await asyncio.sleep(.01)
                    return sound
                mic.stdout.readexactly=read
                ws=MagicMock()
                ws.send=AsyncMock()
                queue=[{'setupComplete':{}}]
                if speaking:
                    audio={'mimeType':'audio/pcm','data':base64.b64encode(sound).decode()}
                    queue.append({'serverContent':{'modelTurn':{'parts':[{'inlineData':audio}]}}})
                async def receive():
                    if queue:return json.dumps(queue.pop(0))
                    await asyncio.Event().wait()
                ws.recv=receive
                ctx=MagicMock()
                ctx.__aenter__=AsyncMock(return_value=ws)
                ctx.__aexit__=AsyncMock(return_value=False)
                player=MagicMock(returncode=None)
                player.wait=AsyncMock()
                player.stdin.drain=AsyncMock()
                with patch.dict(sys.modules,{'websockets':types.SimpleNamespace(connect=lambda *a,**k:ctx)}),patch('manu.live.open_mic',AsyncMock(return_value=mic)),patch('asyncio.create_subprocess_exec',AsyncMock(return_value=player)),patch('manu.live.Interruption') as detector:
                    detector.return_value.recent=[sound]
                    detector.return_value.check.side_effect=lambda pcm,active:active==speaking
                    self.assertEqual(await asyncio.wait_for(live.session('fake','invité',local),3),'interrupt')
                    self.assertEqual(live.resume,(mic,(sound,)))
                    self.assertNotIn('pending_prompt',state)
                    self.assertEqual(state['face'],'listen')
                    if speaking:player.kill.assert_called_once()
                    await live.release_resume()
                    mic.wait.assert_awaited_once()

class LanguageTests(unittest.TestCase):
    def test_franco_arabe(self):
        from manu.settings_api import home, update
        with tempfile.TemporaryDirectory() as d:
            store=Store(d)
            store.config['personality']={'humour':73}
            self.assertNotIn('wallah',store.prompt('invité'))
            update(store,{},dict(register='Franco-arabe'))
            store=Store(d)
            self.assertIn('selected>Franco-arabe',home(store,{},'token'))
            self.assertEqual(store.config['personality']['humour'],73)
            prompt=store.prompt('invité')
            self.assertIn('wallah',prompt)
            self.assertNotIn('uniquement en français',prompt)
            store.config['profiles']['invité']['personality']={'register':'Courant'}
            self.assertNotIn('wallah',store.prompt('invité'))
            with self.assertRaises(ValueError):update(store,{},dict(register='autre'))

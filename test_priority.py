import asyncio
import json
import tempfile
import unittest
from unittest.mock import AsyncMock, MagicMock,patch
from manu.main import App
from manu.core import Store
from manu.priority import matches_stop,Monitor,StopGate,standalone,hypothesis
from manu.settings_api import home,update


class StopTests(unittest.IsolatedAsyncioTestCase):
    def test_revised_speaker_echo_is_not_a_command(self):
        gate=StopGate()
        self.assertFalse(gate.accept(True,False,True))
        self.assertFalse(gate.accept(True,False,True))
        self.assertFalse(gate.accept(False,True,True))
        self.assertFalse(gate.accept(True,False,True))
        self.assertTrue(gate.accept(True,True,True))

    def test_stable_stop_over_speaker_and_immediate_in_quiet(self):
        gate=StopGate()
        self.assertEqual([gate.accept(True,False,True) for _ in range(3)],
                         [False,False,True])
        self.assertTrue(StopGate().accept(True,False,False))

    def test_false_stop_embedded_in_speaker_output(self):
        for transcript in ("stop manu stop des","manu stop [unk]","ma commande manu stop"):
            self.assertFalse(standalone(transcript,"Manu stop"))
        for transcript in ("Stop MANU !","wesh Manu stop","Manu stop merci"):
            self.assertTrue(standalone(transcript,"Manu stop"))
        self.assertTrue(standalone("bonne nuit","Bonne nuit"))
        engine=MagicMock()
        engine.AcceptWaveform.return_value=True
        engine.Result.return_value=json.dumps({"text":"stop manu","result":[
            {"word":"stop","conf":.4},{"word":"manu","conf":1.}]})
        match,final,isolated=hypothesis(engine,b"", "Manu stop")
        self.assertFalse(StopGate().accept(match,final,True,isolated))
        self.assertTrue(StopGate().accept(match,final,False,isolated))

    def test_unconfirmed_partial_cannot_stop_playback(self):
        engine=MagicMock()
        engine.AcceptWaveform.return_value=False
        engine.PartialResult.return_value=json.dumps({"partial":"manu stop"})
        gate=StopGate()
        for _ in range(6):
            match,final,isolated=hypothesis(engine,b"", "Manu stop")
            self.assertFalse(gate.accept(match,final,True,isolated))

    def test_phrase(self):
        self.assertTrue(matches_stop('MANU, stop !','Manu stop'))
        self.assertFalse(matches_stop('manu stoppe la radio','Manu stop'))
        self.assertFalse(matches_stop('Manu stop','bonne nuit'))
        with tempfile.TemporaryDirectory() as d:
            store=Store(d)
            self.assertIn('Manu stop',home(store,{},'nonce'))
            update(store,{},dict(stop_phrase='Bonne nuit Manu'))
            self.assertEqual(Store(d).config['stop_phrase'],'Bonne nuit Manu')
            for invalid in ('','MANU','wesh manu','!!!'):
                with self.assertRaises(ValueError):update(store,{},dict(stop_phrase=invalid))

    async def test_parallel(self):
        mic=MagicMock(returncode=0)
        mic.wait=AsyncMock()
        async def read(n):
            await asyncio.sleep(.01)
            return bytes(n)
        mic.stdout.readexactly=read
        engine=MagicMock()
        engine.AcceptWaveform.return_value=False
        engine.PartialResult.return_value=json.dumps({'partial':'manu stop'})
        event=asyncio.Event()
        mon=Monitor(mic,engine,'Manu stop',{'request_stop':event.set})
        try:
            self.assertEqual(len(await mon.stdout.readexactly(3200)),3200)
            await asyncio.wait_for(event.wait(),2)
        finally:await mon.close()
        mic.wait.assert_awaited_once()

    async def test_stop_like_k3(self):
        with tempfile.TemporaryDirectory() as d:
            app=App(Store(d))
            player=MagicMock(returncode=None)
            app.state.update(face='talk',conversation_active=True,speech_player=player,pending_prompt='demande')
            app.live=asyncio.create_task(asyncio.sleep(50))
            old=app.live
            with patch('manu.main.Live.run',AsyncMock()):
                await app.action(3,voice_owner=old)
                self.assertTrue(old.cancelled())
                player.kill.assert_called_once()
                self.assertFalse(app.state['conversation_active'])
                self.assertNotIn('pending_prompt',app.state)
                self.assertEqual(app.state['face'],'sleep')
                await app.action(3,voice_owner=old)
                self.assertFalse(app.state['manual_wake'])
                await app.stop()

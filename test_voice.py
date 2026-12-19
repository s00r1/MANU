import asyncio
import base64
import io
import json
import sys
import tempfile
import types
import unittest
import wave
from unittest.mock import AsyncMock, MagicMock, patch

from manu.core import KeyPool, Store
from manu.face import Face, draw_face
from manu.live import Live
from manu.local import Local, wants_enrollment, local_answer
from manu.settings_api import home, update
from manu.voice import cached_audio, phrases


class VoiceTests(unittest.IsolatedAsyncioTestCase):
    def test_draw_states(self):
        f=Face()
        pen=MagicMock()
        draw_face(pen,f.update(1,'think'))
        self.assertEqual(pen.line.call_count,2)
        quiet=f.update(2,'talk',level=0)
        loud=f.update(2.1,'talk',level=.6)
        self.assertGreater(loud['levels'][-1],quiet['levels'][-1])
        self.assertFalse(loud['thinking'])
        drawing=MagicMock()
        draw_face(drawing,loud)
        self.assertEqual(drawing.rectangle.call_count,2)
        for args in drawing.rectangle.call_args_list:
            x,y,r,b=args.args[0]
            self.assertTrue(0<=x<r<128 and 51<=y<=b<64)
        self.assertEqual(f.update(3,'listen')['levels'],())

    def test_local_bank(self):
        for text in phrases.values():
            with wave.open(io.BytesIO(cached_audio(text))) as f:
                self.assertEqual((f.getnchannels(),f.getsampwidth()),(1,2))
                self.assertGreater(f.getnframes(),4000)
        self.assertIsNone(cached_audio('arbitrary custom phrase'))

    def test_opt_in_only(self):
        self.assertFalse(wants_enrollment('wesh manu'))
        self.assertFalse(wants_enrollment('bonjour'))
        self.assertTrue(wants_enrollment('apprends ma voix'))
        self.assertNotIn('minuteur',local_answer('raconte une histoire'))

    def test_quick_form(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            s.config.update(keys=['private-token'],wifi_ssid='Maison',wifi_password='pw-private',stations={'jazz':'test'})
            result=update(s,{},dict(volume='60',mode='direct'))
            self.assertNotIn('private-token',str(result))
            self.assertNotIn('pw-private',home(s,{},'nonce'))
            saved=Store(d).config
            self.assertEqual(saved['stations'],{'jazz':'test'})
            self.assertEqual(saved['volume'],60)
            self.assertFalse(saved['speaker_guard'])
            self.assertEqual(saved['keys'],['private-token'])
            with self.assertRaises(ValueError):update(s,{},dict(volume='101'))

    def test_spare_key(self):
        pool=KeyPool(['a','b','c'])
        self.assertEqual(pool.choose(),'a')
        pool.disable('b')
        self.assertTrue(pool.rotate('a'))
        self.assertEqual(pool.choose(),'c')
        self.assertFalse(pool.rotate('c'))

    async def test_wake_no_enrollment(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d)
            s.config['keys']=['fake']
            s.config['profiles']['Alice']={'voice_consent':True,'voiceprints':[[1.,0.]]}
            local=Local(s,{'speech_engine':MagicMock()})
            local.speech.feed.return_value={'text':'wesh manu'}
            mic=MagicMock(returncode=0)
            mic.stdout.readexactly=AsyncMock(return_value=bytes(3200))
            mic.wait=AsyncMock()
            with patch('manu.local.open_mic',AsyncMock(return_value=mic)),patch('manu.enrollment.enroll',AsyncMock()) as enroll:
                self.assertEqual(await local.wait(),'invité')
                enroll.assert_not_awaited()
                self.assertTrue(local.state['greet_on_connect'])

    async def dropped(self,event):
        with tempfile.TemporaryDirectory() as d:
            store=Store(d)
            state={'pending_prompt':'question unique'}
            live=Live(store,state)
            local=Local(store,state)
            local.speech=MagicMock()
            mic=MagicMock(returncode=0)
            mic.wait=AsyncMock()
            mic.stdout.readexactly=lambda n:asyncio.Event().wait()
            ws=MagicMock()
            ws.send=AsyncMock()
            parts=[json.dumps({'setupComplete':{}})]
            if event:parts.append(json.dumps(event))
            ws.recv=AsyncMock(side_effect=parts+[ConnectionError('network')])
            ctx=MagicMock()
            ctx.__aenter__=AsyncMock(return_value=ws)
            ctx.__aexit__=AsyncMock(return_value=False)
            player=MagicMock(returncode=None)
            player.wait=AsyncMock()
            player.stdin.drain=AsyncMock()
            with patch.dict(sys.modules,{'websockets':types.SimpleNamespace(connect=lambda *a,**k:ctx)}),patch('manu.live.open_mic',AsyncMock(return_value=mic)),patch('asyncio.create_subprocess_exec',AsyncMock(return_value=player)):
                with self.assertRaises(ConnectionError):
                    await live.session('fake','invité',local)
            return state.get('pending_prompt')

    async def test_retry_before_audio(self):
        self.assertEqual(await self.dropped(None),'question unique')

    async def test_no_retry_after_audio(self):
        audio={'inlineData':{'mimeType':'audio/pcm','data':base64.b64encode(bytes(32)).decode()}}
        self.assertIsNone(await self.dropped({'serverContent':{'modelTurn':{'parts':[audio]}}}))

    async def test_no_retry_after_tool(self):
        self.assertIsNone(await self.dropped({'toolCall':{'functionCalls':[]}}))

    def test_puck_defaults_and_custom_voice(self):
        from manu.voice import greeting
        from manu.personality import effective
        from manu.core import DEFAULT
        state={}
        self.assertEqual(effective(DEFAULT,'invité')['character'],'Pote chambreur')
        self.assertEqual(len({greeting(DEFAULT,'invité',state) for i in range(3)}),3)
        self.assertEqual(greeting(dict(DEFAULT,voice='Kore'),'invité',state),phrases['ready'])

    def test_listening_indicator(self):
        from manu.hardware import render_eyes
        for mode,extra in [('sleep',{}),('idle',{}),('think',{}),('talk',{}),
                           ('setup',{}),('listen',{'muted':True}),('listen',{'alarm_active':True})]:
            pen=MagicMock()
            render_eyes(pen,Face(),extra,{},1,mode)
            self.assertFalse(any(call.kwargs['fill']==255 for call in pen.ellipse.call_args_list))
        for mode in ('listen','enroll'):
            for t,box in [(0,(62,58,66,62)),(.8,(63,59,65,61))]:
                pen=MagicMock()
                render_eyes(pen,Face(),{}, {},t,mode)
                pen.ellipse.assert_any_call(box,fill=255)

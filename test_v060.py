import asyncio,json,tempfile,types,sys,unittest
from unittest.mock import patch,AsyncMock,MagicMock
from manu.core import Store
from manu.local import Local
from manu.live import Live
from manu.turns import route,Metrics,text_turn

def sample(vector,text='une demande complète',frames=100):
    return {'text':text,'spk':vector,'spk_frames':frames}
PROFILES={'invité':{},'Alice':{'voice_consent':True,'voiceprints':[[1.,0.,0.]]},'Bob':{'voice_consent':True,'voiceprints':[[0.,1.,0.]]}}

class Routing(unittest.TestCase):
    def test_known_switch(self):
        d=route(PROFILES,'Alice',sample([0.,1.,0.]))
        self.assertEqual((d.kind,d.profile),('switch','Bob'))
    def test_same_speaker(self):
        self.assertEqual(route(PROFILES,'Alice',sample([1.,0.,0.])).kind,'send')
    def test_short_turn_neutral(self):
        d=route(PROFILES,'Alice',sample([1.,0.,0.],frames=20))
        self.assertEqual((d.kind,d.profile),('switch','invité'))
    def test_ambiguous_neutral(self):
        d=route(PROFILES,'Alice',sample([1.,1.,0.]),threshold=.65)
        self.assertEqual((d.kind,d.profile),('switch','invité'))
    def test_novel_guest(self):
        self.assertEqual(route(PROFILES,'invité',sample([0.,0.,1.])).kind,'unknown')
    def test_sleep_and_empty(self):
        self.assertEqual(route(PROFILES,'Alice',sample([1.,0.,0.],'bonne nuit'),sleep_phrase='bonne nuit').kind,'sleep')
        self.assertEqual(route(PROFILES,'Alice',{}).kind,'ignore')
    def test_no_pcm_in_payload(self):
        self.assertEqual(text_turn('bonjour')['clientContent']['turns'][0]['parts'],[{'text':'bonjour'}])
    def test_metrics_bounded(self):
        m=Metrics()
        for i in range(40):m.begin();m.first_audio()
        self.assertEqual(m.report()['mesures'],30)

class LiveSwitch(unittest.IsolatedAsyncioTestCase):
    async def test_real_session_does_not_send_new_speaker_to_old_context(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['profiles'].update(PROFILES);s.add('Alice','utilisateur','secret alice');s.add('Bob','utilisateur','secret bob')
            state={};live=Live(s,state);local=Local(s,state)
            local.speech=MagicMock()
            local.speech.feed.return_value=sample([0.,1.,0.],'question de Bob')
            mic=MagicMock();mic.returncode=None;mic.stdout.readexactly=AsyncMock(return_value=bytes(3200));mic.wait=AsyncMock(return_value=0)
            ws=MagicMock();ws.send=AsyncMock()
            async def recv():
                if not getattr(recv,'started',False):recv.started=True;return json.dumps({'setupComplete':{}})
                await asyncio.Event().wait()
            ws.recv=recv
            cm=MagicMock();cm.__aenter__=AsyncMock(return_value=ws);cm.__aexit__=AsyncMock(return_value=False)
            with patch.dict(sys.modules,{'websockets':types.SimpleNamespace(connect=lambda *a,**k:cm)}),patch('manu.live.open_mic',AsyncMock(return_value=mic)):
                self.assertEqual(await asyncio.wait_for(live.session('test','Alice',local),2),'switch')
            payloads=[json.loads(c.args[0]) for c in ws.send.await_args_list]
            self.assertEqual(len(payloads),1)
            prompt=payloads[0]['setup']['systemInstruction']['parts'][0]['text']
            self.assertIn('secret alice',prompt);self.assertNotIn('secret bob',prompt);self.assertNotIn('question de Bob',prompt)
            self.assertEqual(state['speaker_handoff']['profile'],'Bob')
            self.assertNotIn('question de Bob',str(s.history('Alice')))
            mic.kill.assert_called_once()
    async def test_new_session_uses_new_profile(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['profiles'].update(PROFILES);s.config['keys']=['a'];state={};live=Live(s,state);seen=[]
            async def session(key,profile,local):
                seen.append((profile,state.get('pending_prompt')))
                if profile=='Alice':
                    state['speaker_handoff']={'kind':'switch','profile':'Bob','text':'ma question','sample':{}}
                    return 'switch'
                raise asyncio.CancelledError
            live.session=session
            with patch('manu.live.Local') as local:
                local.return_value.wait=AsyncMock(return_value='Alice');local.return_value.music.stop=AsyncMock()
                with self.assertRaises(asyncio.CancelledError):await live.run()
            self.assertEqual(seen,[('Alice',None),('Bob','ma question')])
            self.assertEqual(state['metrics'].switches,1)

import asyncio, json, tempfile, types, sys, unittest, http.cookiejar, urllib.request, urllib.parse
from unittest.mock import patch, AsyncMock, MagicMock
from manu.room import Room
from manu.core import Store
from manu.live import Live
from manu.local import Local
from manu.enrollment import enroll_group
from manu.turns import route
from manu.portal import create_portal

def sample(v,text='Nous parlons du voyage',frames=100):
    return {'spk':v,'spk_frames':frames,'text':text}

class Collective(unittest.TestCase):
    def test_one_thread_for_three_people(self):
        r=Room();r.join('Alice')
        r.add('Alice','On part à Marseille','Bonne idée.')
        r.join('Bob');r.add('Bob','Et en train ?','Oui.')
        r.join('Claire');r.add('Claire','Combien de temps ?','Trois heures environ.')
        r.join('Alice')
        data=json.loads(r.context())
        self.assertEqual(data['participants'],['Alice','Bob','Claire'])
        self.assertEqual([x['personne'] for x in data['tours']],['Alice','Bob','Claire'])
        self.assertTrue(r.group);self.assertEqual(r.current,'Alice')
        self.assertIn('Marseille',r.prompt())
    def test_bounds_and_interruption(self):
        r=Room(limit=4,char_limit=350)
        for i in range(10):r.add('Alice','phrase '+str(i),'non entendue',False)
        data=json.loads(r.context())
        self.assertLessEqual(len(data['tours']),4)
        self.assertNotIn('non entendue',r.context())
        self.assertIn('phrase 9',r.context())
        self.assertEqual(Room().report()['tours partagés'],0)
    def test_private_context_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['profiles']['Alice']={'preferences':'secret privé','style':'style familier'};s.add('Alice','utilisateur','ancien secret')
            self.assertIn('ancien secret',s.prompt('Alice'))
            p=s.prompt('Alice',private=False)
            self.assertNotIn('ancien secret',p);self.assertNotIn('secret privé',p);self.assertIn('style familier',p)
    def test_portal_directory(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['profiles']['Claire']={'voice_consent':True,'voiceprints':[[1.,0.],[1.,.1]],'enrollment_method':'group','last_seen':1700000000,'sessions_seen':1}
            server=create_portal(s,{},'127.0.0.1',0);url=f'http://127.0.0.1:{server.server_port}'
            client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            try:
                client.open(url+'/login',urllib.parse.urlencode({'password':s.ap_password}).encode()).read()
                page=client.open(url+'/?profile=Claire').read().decode()
                for phrase in ('Claire','Inscription en discussion','Dernière détection','group_context','person_filter'):self.assertIn(phrase,page)
            finally:server.shutdown();server.server_close()

class GroupSession(unittest.IsolatedAsyncioTestCase):
    async def test_quick_enrol_and_recognize_again(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);local=Local(s,{});local.say=AsyncMock(return_value=True)
            initial=sample([1.,0.,0.])
            answers=[{'text':'Claire'},{'text':'oui'},sample([1.,.02,0.])]
            with patch('manu.enrollment.ask',AsyncMock(side_effect=answers)) as ask:
                self.assertEqual(await enroll_group(local,initial),'Claire')
                self.assertEqual(await enroll_group(local,initial),'Claire')
                self.assertEqual(ask.await_count,3)
            p=Store(d).config['profiles']['Claire']
            self.assertEqual(len(p['voiceprints']),2);self.assertTrue(p['voice_consent'])
            self.assertEqual(route(s.config['profiles'],'Bob',initial).profile,'Claire')
    async def test_refusal_no_profile(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);local=Local(s,{});local.say=AsyncMock(return_value=True)
            with patch('manu.enrollment.ask',AsyncMock(side_effect=[{'text':'Claire'},{'text':'non'}])):
                self.assertEqual(await enroll_group(local,sample([1.,0.])),'invité')
            self.assertNotIn('Claire',s.config['profiles'])
    async def test_switch_preserves_topic_and_personality_not_private(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['profiles'].update({'Alice':{'voice_consent':True,'voiceprints':[[1.,0.]],'preferences':'secret Alice'},'Bob':{'voice_consent':True,'voiceprints':[[0.,1.]],'style':'Vouvoiement strict','voice':'Charon','preferences':'secret Bob'}})
            s.add('Alice','utilisateur','ancien secret Alice');s.add('Bob','utilisateur','ancien secret Bob')
            room=Room();room.join('Alice');room.add('Alice','On organise un voyage à Lyon','Parlons du train.');room.join('Bob')
            state={'room':room,'pending_prompt':'Et les horaires ?'};live=Live(s,state);local=Local(s,state);local.speech=MagicMock()
            local.say=AsyncMock(return_value=True)
            mic=MagicMock();mic.returncode=None;mic.stdout.readexactly=AsyncMock(return_value=bytes(3200));mic.wait=AsyncMock(return_value=0)
            local.speech.feed.return_value=sample([1.,0.],'Je préfère partir tôt')
            ws=MagicMock();ws.send=AsyncMock();messages=iter([{'setupComplete':{}},{'serverContent':{'outputTranscription':{'text':'Le matin.'},'turnComplete':True}}])
            async def recv():
                try:return json.dumps(next(messages))
                except StopIteration:await asyncio.Event().wait()
            ws.recv=recv;cm=MagicMock();cm.__aenter__=AsyncMock(return_value=ws);cm.__aexit__=AsyncMock(return_value=False)
            with patch.dict(sys.modules,{'websockets':types.SimpleNamespace(connect=lambda *a,**k:cm)}),patch('manu.live.open_mic',AsyncMock(return_value=mic)):
                self.assertEqual(await asyncio.wait_for(live.session('test','Bob',local),2),'switch')
            payloads=[json.loads(c.args[0]) for c in ws.send.await_args_list]
            setup=payloads[0]['setup'];p=setup['systemInstruction']['parts'][0]['text']
            self.assertIn('voyage à Lyon',p);self.assertIn('Vouvoiement strict',p)
            self.assertNotIn('secret Alice',p);self.assertNotIn('secret Bob',p)
            self.assertEqual(setup['generationConfig']['speechConfig']['voiceConfig']['prebuiltVoiceConfig']['voiceName'],'Charon')
            self.assertNotIn('manu_memory',[a['name'] for a in setup['tools'][0]['functionDeclarations']])
            self.assertIn('Et les horaires ?',str(s.history('Bob')))
            self.assertNotIn('Le matin.',str(s.history('Bob')))
            self.assertIn('Le matin.',room.context())
            self.assertEqual(state['speaker_handoff']['profile'],'Alice')

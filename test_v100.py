import datetime as dt
import json
import tempfile
import unittest

from manu.alarms import Alarms
from manu.core import Store
from manu.settings_api import home, update
from manu.tempo import percent


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.store=Store(d.name)
        self.now=dt.datetime(2026,12,14,20,tzinfo=dt.timezone.utc).timestamp()
        self.a=Alarms(self.store,clock=lambda:self.now)

    def test_calendar(self):
        for phrase,expected in [
            ('réveille moi le 20 décembre 2026 à onze heures vingt cinq','20/12/2026 à 11:25'),
            ('réveille-moi vendredi à 8h','18/12/2026 à 08:00'),
            ('réveille-moi après demain à 07:15','16/12/2026 à 07:15'),
            ('rappelle moi le 20 décembre 2027 à 11 h 25 de reprendre le dossier des visites','20/12/2027 à 11:25')]:
            result=self.a.voice(phrase,'Alice')
            self.assertTrue(result['ok'])
            self.assertIn(expected,result['message'])
        self.assertIn('Reprendre le dossier des visites',result['message'])

    def test_avoid_accidental_alarms(self):
        for phrase in ('ne mets pas de minuteur de cinq minutes',
                       'pourquoi mon réveil sonne dans cinq minutes',
                       'réveille moi le 31 février 2027 à sept heures',
                       'réveille moi le 20 décembre à onze heures',
                       'réveille moi le 12 décembre 2026 à huit heures',
                       'réveille moi mercredi prochain à neuf heures',
                       'réveille moi le 24 décembre 2026 à 8h avec la radio',
                       'mets un minuteur de deux minutes et dix'):
            result=self.a.voice(phrase,'Alice')
            self.assertFalse(result and result['ok'],phrase)
        self.assertEqual(self.a.list(),[])
        self.assertIsNone(self.a.voice('quelle heure est-il à Tokyo','Alice'))

    def test_durations(self):
        for phrase,delay in [
            ("minuteur d'une heure et quart",4500),
            ('minuteur de trois minutes et trente secondes',210),
            ('minuteur de vingt secondes',20),
            ('minuteur de 1h15',4500),
            ('rappelle moi dans vingt minutes de prendre le train',1200),
            ('rappelle moi de ne pas oublier le lait dans dix minutes',600),
            ('rappelle moi de téléphoner à Paul dans une heure et demie',5400)]:
            result=self.a.voice(phrase,'Alice')
            self.assertEqual(result['due']-self.now,delay,phrase)
        self.assertIn('Telephoner a paul',result['message'])

    def test_partial_settings_recovery(self):
        cfg={'wifi_ssid':'Maison','profiles':{'invité':None},'stations':None,
             'speech_rates':[],'personality':{'register':'obsolète'},'active_profile':[]}
        self.store.cfgfile.write_text(json.dumps(cfg),'utf8')
        store=Store(self.store.path)
        self.assertEqual(store.config['wifi_ssid'],'Maison')
        self.assertIn('Vitesse de parole',home(store,{},'token'))
        self.assertEqual(percent(store.config,'invité'),109)
        with self.assertRaises(ValueError):update(store,{},dict(wake_phrase='...'))

class ConversationTests(unittest.IsolatedAsyncioTestCase):
    def test_long_turn(self):
        from unittest.mock import MagicMock
        from manu.endpoint import Endpoint
        voiced=(450).to_bytes(2,'little')*1600
        soft=(110).to_bytes(2,'little')*1600
        silence=bytes(3200)
        r=MagicMock()
        r.AcceptWaveform.return_value=False
        r.PartialResult.return_value='{"partial":"voici mon histoire"}'
        r.FinalResult.side_effect=['{"text":"voici le début","spk":[1],"spk_frames":230}',
                                   '{"text":"puis la suite","spk_frames":10}']
        end=Endpoint()
        for pcm in [voiced]*45+[silence]*13+[soft]*20+[voiced]*260+[silence]*18:
            self.assertIsNone(end.decode(r,pcm))
        turn=end.decode(r,silence)
        self.assertEqual(turn['text'],'voici le début puis la suite')
        self.assertEqual(turn['spk_frames'],230)
        self.assertFalse(end.active)

    def test_vosk_subsegment(self):
        from unittest.mock import MagicMock
        from manu.endpoint import Endpoint
        r=MagicMock()
        r.AcceptWaveform.side_effect=[True]+[False]*20
        r.Result.return_value='{"text":"les premiers mots"}'
        r.PartialResult.return_value='{"partial":""}'
        r.FinalResult.return_value='{"text":"et les derniers"}'
        end=Endpoint()
        self.assertIsNone(end.decode(r,(350).to_bytes(2,'little')*1600))
        for _ in range(10):answer=end.decode(r,bytes(3200))
        self.assertEqual(answer['text'],'les premiers mots et les derniers')

    async def test_reverse_stop(self):
        from unittest.mock import MagicMock
        from manu.priority import matches_stop
        from manu.radio import listen
        from manu.live import Live
        for phrase in ('Stop MANU !','Manu, stop'):
            self.assertTrue(matches_stop(phrase,'Manu stop'))
            self.assertFalse(matches_stop(phrase,'Bonne nuit'))
        recognizer=MagicMock()
        recognizer.AcceptWaveform.return_value=False
        recognizer.PartialResult.return_value='{"partial":"stop manu"}'
        self.assertEqual(listen(recognizer,b''),'priority_stop')
        with tempfile.TemporaryDirectory() as d:
            stop=MagicMock()
            state={'pending_prompt':'Stop Manu','request_stop':stop}
            app=Live(Store(d),state)
            self.assertEqual(await app.session('dummy','invité',MagicMock()),'sleep')
            stop.assert_called_once()
            self.assertNotIn('pending_prompt',state)

    def test_microphone_noise_does_not_hold_turn_open(self):
        from unittest.mock import MagicMock
        from manu.endpoint import Endpoint
        from array import array
        def block(level):
            return array('h',[level,-level]*800).tobytes()
        for fallback in (False,True):
            e=Endpoint(conversational=True)
            e.detector.close()
            e.detector=MagicMock()
            e.detector.speech.return_value=None if fallback else True
            r=MagicMock()
            r.AcceptWaveform.return_value=False
            r.PartialResult.return_value='{"partial":"ma question"}'
            r.FinalResult.return_value='{"text":"ma question"}'
            for i in range(32):self.assertIsNone(e.decode(r,block(450)))
            answers=[]
            for level in [74,91,104,130,86,114,260]*10:
                result=e.decode(r,block(level))
                if result:answers.append(result['text'])
            self.assertEqual(answers,['ma question'])
            self.assertFalse(e.active)

    def test_spoken_cue_keeps_previous_phrase(self):
        import json
        from unittest.mock import MagicMock
        from manu.endpoint import Endpoint,ReplyCue
        recognizer=MagicMock()
        recognizer.AcceptWaveform.side_effect=[True]+[False]*30
        recognizer.Result.return_value='{"text":"quelle heure est il"}'
        recognizer.PartialResult.return_value='{"partial":""}'
        recognizer.FinalResult.return_value='{"text":"réponds"}'
        e=Endpoint()
        e.cue=ReplyCue(MagicMock())
        def result(text):
            return json.dumps({'text':text,'result':[dict(conf=.93,start=.42,end=.79)]})
        for phrase in ('qui répond','personne ne répond','la réponse','réponds en arabe'):
            e.cue.engine.FinalResult.return_value=result(phrase)
            self.assertFalse(e.cue.matches(bytes(3200)))
        e.cue.engine.FinalResult.return_value=result('répond')
        for b in [(350).to_bytes(2,'little')*1600]*12+[bytes(3200)]:
            self.assertIsNone(e.decode(recognizer,b))
        self.assertEqual(e.decode(recognizer,bytes(3200)),dict(text='quelle heure est il',forced=True))

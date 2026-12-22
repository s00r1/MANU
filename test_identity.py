import json
import re
import tempfile
import unittest
import urllib.parse
import urllib.request
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from manu import priority
from manu.core import Store
from manu.enrollment import enroll
from manu.local import Local, Speech, identify, local_answer, wake_match, wake_request
from manu.personality import effective, has_style
from manu.portal import create_portal
from manu.radio import listen
from manu.settings_api import home, update
from manu.styles import direction
from manu.turns import route, note_speaker, speaker_status
from manu.voice import greeting, phrases


class Settings(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.store = Store(self.folder)

    def test_change_name_then_change_both_commands(self):
        s = self.store
        self.assertIn('name="name"', home(s, {}, 'nonce'))
        self.assertIn('name="style"', home(s, {}, 'nonce'))
        saved = update(s, {}, dict(name='  Léo  ', wake_phrase='wesh manu', stop_phrase='Manu stop'))
        self.assertEqual(saved['wake_phrase'], 'wesh Léo')
        self.assertEqual(saved['stop_phrase'], 'Léo stop')
        self.assertIn('Léo stop', saved['confirmation'])
        self.assertEqual(local_answer('Qui es-tu ?', 'Léo'), 'Je m’appelle Léo.')
        self.assertIn('Tu es Léo', Store(self.folder).prompt('invité'))
        for call in ('Léo', 'Wesh Léo', 'Salut Léo', 'bonjour Léo'):
            self.assertTrue(wake_match(call, saved['wake_phrase'], 'Léo'))
        for call in ('Salut Manu', 'Léon', 'Manu', 'Leo [unk]'):
            self.assertIsNone(wake_match(call, saved['wake_phrase'], 'Léo'))
        for phrase in ('Stop Léo', 'Léo, stop !'):
            self.assertTrue(priority.matches_stop(phrase, saved['stop_phrase'], 'Léo'))
        self.assertFalse(priority.matches_stop('Stop Manu', saved['stop_phrase'], 'Léo'))
        update(s, {}, dict(wake_phrase='Coucou robot', stop_phrase='Bonne nuit'))
        update(s, {}, dict(name='Mila'))
        c = Store(self.folder).config
        self.assertEqual((c['wake_phrase'], c['stop_phrase']), ('Coucou robot', 'Bonne nuit'))
        self.assertIsNone(wake_match('wesh mila', c['wake_phrase'], c['name']))
        self.assertFalse(priority.matches_stop('mila stop', c['stop_phrase'], c['name']))
        self.assertEqual(wake_request('Coucou robot, donne-moi la météo', 'Coucou robot', 'Mila'),
                         'donne moi la meteo')

    def test_legacy_config_repaired_only_once(self):
        self.store.cfgfile.write_text(json.dumps(dict(name='Anna', speaker_guard=False, profiles={
            'Paul':dict(voice_consent=True,voiceprints=[[1.,0.]])})), encoding='utf8')
        s = Store(self.folder)
        self.assertEqual(s.config['wake_phrase'], 'wesh Anna')
        self.assertEqual(s.config['stop_phrase'], 'Anna stop')
        self.assertTrue(s.config['speaker_guard'])
        update(s, {}, dict(mode='direct', wake_phrase='wesh manu'))
        saved = Store(self.folder).config
        self.assertFalse(saved['speaker_guard'])
        self.assertEqual(saved['wake_phrase'], 'wesh manu')

    def test_learn_from_simple_page_does_not_grant_consent(self):
        saved=update(self.store,{},dict(new_profile='Anaïs'))
        self.assertIn('Anaïs',saved['confirmation'])
        c=Store(self.folder).config
        self.assertEqual('Anaïs',c['enroll_profile'])
        self.assertFalse(c['profiles']['Anaïs']['voice_consent'])
        self.assertNotIn('voiceprints',c['profiles']['Anaïs'])
        with self.assertRaises(ValueError):update(self.store,{},dict(new_profile='Anais'))
        with self.assertRaises(ValueError):update(self.store,{},dict(new_profile='Bob'))

    def test_last_speaker_diagnostic_never_stores_audio_or_guesses(self):
        state={}
        c=self.store.config
        sample=dict(spk_frames=110,spk=[1.,0.],text='private words')
        note_speaker(state,c,sample,'invité')
        self.assertIn('Aucune voix apprise',speaker_status(state,c))
        c['profiles']['Alice']=dict(voice_consent=True,voiceprints=[[1.,0.]])
        note_speaker(state,c,{},'invité')
        self.assertIn('trop brève',speaker_status(state,c))
        note_speaker(state,c,sample,'Alice')
        self.assertIn('Voix reconnue — Alice',home(self.store,state,'nonce'))
        self.assertNotIn('private words',str(state))
        self.assertNotIn('spk',str(state))
        del c['profiles']['Alice']
        self.assertNotIn('Alice',speaker_status(state,c))
        c['speaker_guard']=False
        self.assertIn('Audio direct',speaker_status(state,c))

    def test_invalid_edit_is_atomic(self):
        s = self.store
        for changes in (dict(name=' '), dict(name='***'), dict(wake_phrase=''),
                        dict(name='Zoé', stop_phrase='zoe'), dict(wake_phrase='Stop Manu')):
            with self.assertRaises(ValueError):
                update(s, {}, {**changes,'style':'test'})
            self.assertEqual(s.config['name'], 'Manu')
            self.assertNotEqual(s.config['style'], 'test')

    def test_both_forms_report_the_applied_commands_and_keep_profiles_separate(self):
        s = self.store
        s.config['profiles']['Alice'] = dict(voice_consent=True,voiceprints=[[1.,0.]],
            style='style privé',preferences='blague privée',voice='Kore',personality={'humour':80})
        server = create_portal(s, {}, '127.0.0.1', 0, direct=True)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f'http://127.0.0.1:{server.server_port}'
        page = urllib.request.urlopen(url+'/advanced?profile=Alice').read().decode()
        token = re.search('name="csrf" value="([^"]+)"',page)[1]

        def post(path, **data):
            payload = urllib.parse.urlencode(dict(data,csrf=token)).encode()
            return urllib.request.urlopen(url+path,payload).read().decode()

        self.assertIn('wesh Hugo', post('/api/settings', name='Hugo', style='Sois calme.'))
        self.assertIn('Lila stop',post('/save', name='Lila', selected_profile='Alice',
                                       wake_phrase='wesh Hugo', stop_phrase='Hugo stop'))
        self.assertTrue(s.config['profiles']['Alice']['voiceprints'])
        self.assertTrue(s.config['speaker_guard'])
        self.assertTrue(s.config['stations'])
        post('/save', selected_profile='Alice', new_profile='Bob', profile_style='style privé',
             preferences='blague privée', profile_voice='Kore', person_humour='80',
             profile_tone='Parle doucement', voice_consent='on')
        c = Store(self.folder).config
        self.assertTrue(c['profiles']['Alice']['voiceprints'])
        self.assertFalse(c['profiles']['Bob']['voice_consent'])
        self.assertNotIn('privé', str(c['profiles']['Bob']))
        self.assertNotIn('Kore', str(c['profiles']['Bob']))
        self.assertNotIn('humour', str(c['profiles']['Bob']))
        self.assertEqual(c['profiles']['Bob']['tone'], 'Parle doucement')
        self.assertEqual(c['enroll_profile'], 'Bob')
        post('/save', selected_profile='Bob', name='Lila')
        self.assertEqual(s.config['enroll_profile'], 'Bob')
        post('/save', selected_profile='Alice', forget_voice='on')
        self.assertNotIn('voiceprints',s.config['profiles']['Alice'])

    def test_edit_excludes_stale_history_but_preserves_archive(self):
        s = self.store
        s.config['profiles']['Alice'] = {'style':'Emploie le vouvoiement.'}
        update(s, {}, dict(style='Taquine Jules.'))
        s.add('Alice', 'Manu', 'Une blague sur Jules.')
        self.assertIn('Jules', s.prompt('Alice'))
        update(s, {}, dict(style='Reste sérieux.'))
        s = Store(self.folder)
        self.assertIn('Jules', str(s.history('Alice')))
        s.add('Alice', 'utilisateur', 'Donne la météo.')
        prompt = s.prompt('Alice')
        self.assertIn('météo', prompt)
        self.assertIn('vouvoiement', prompt)
        self.assertIn('Reste sérieux.', prompt)
        self.assertNotIn('Jules', prompt)
        self.assertNotIn('Pote chambreur', prompt)
        self.assertNotIn('Humour : 100', prompt)
        self.assertNotIn('Exemple de diction', direction(effective(s.config,'Alice'),has_style(s.config,'Alice')))
        self.assertEqual(greeting(s.config,'Alice',{}),phrases['ready'])
        update(s, {}, dict(style=''))
        self.assertNotIn('Reste sérieux.', s.prompt('Alice'))
        self.assertNotIn('Jules', s.prompt('Alice'))


class VoiceCommands(unittest.TestCase):
    def test_complete_commands_in_each_decoder_and_unknown_words(self):
        speech = Speech.__new__(Speech)
        speech.model = MagicMock()
        speech.model.vosk_model_find_word.side_effect = lambda w: 1 if w in {
            'wesh','bonjour','salut','pé','pi','to','stop'} else -1
        speech.spk = MagicMock()
        speech.cls = MagicMock()
        for engine in (speech.wake_recognizer('wesh Pépito','Pépito','Pépito stop'),
                       speech.radio_recognizer('wesh Pépito','Pépito stop','Pépito'),
                       priority.recognizer(speech,'Pépito stop','Pépito','wesh Pépito')):
            engine.engine.Result.return_value = json.dumps({'text':'wesh pé pi to','spk_frames':110})
            self.assertEqual(json.loads(engine.Result()),dict(text='wesh pépito',spk_frames=110))
            engine.engine.PartialResult.return_value = '{"partial":"stop pé pi to"}'
            self.assertEqual(json.loads(engine.PartialResult())['partial'],'stop pépito')
        for call in speech.cls.call_args_list:
            grammar=json.loads(call.args[2])
            self.assertIn('wesh pé pi to',grammar)
            self.assertIn('stop pé pi to',grammar)
            self.assertNotIn('wesh manu',grammar)
        with self.assertRaises(ValueError):
            priority.validate('stop xyz','wesh xyz','xyz',speech)

    def test_radio_uses_current_commands(self):
        r = MagicMock()
        r.AcceptWaveform.return_value=True
        for text, expected in (('manu coupe la radio',''),('wesh manu',''),
                               ('coucou robot baisse le son','baisse le son'),
                               ('bonne nuit','priority_stop'),('stop manu','')):
            r.Result.return_value=json.dumps({'text':text})
            self.assertEqual(listen(r,b'',False,'coucou robot','bonne nuit','Léo'),expected)

    def test_ambiguous_or_short_utterances_remain_guest(self):
        people={'Alice':dict(voice_consent=True,voiceprints=[[1.,0.],[.99,.1]]),
                'Bob':dict(voice_consent=True,voiceprints=[[0.,1.],[.1,.99]]),
                'Sam':dict(voice_consent=False,voiceprints=[[1.,1.]])}
        self.assertEqual(identify(people,[1.,1.]),'invité')
        for frames, vector, name in [(45,[1.,0.],'invité'), (100,[1.,0.],'Alice'), (120,[0.,1.],'Bob')]:
            decision=route(people,'invité',dict(spk=vector,spk_frames=frames,text='quel temps fera-t-il'))
            self.assertEqual(decision.profile,name)


class Enrolment(unittest.IsolatedAsyncioTestCase):
    async def test_learning_a_voice_enables_routing_after_consent_only(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Store(folder)
            s.config.update(speaker_guard=False,name='Léo')
            s.config['profiles']['Alice']={}
            local=Local(s,{})
            local.say=AsyncMock()
            with patch('manu.enrollment.ask',AsyncMock(return_value=dict(text='non'))):
                await enroll(local,target='Alice')
            self.assertFalse(s.config['speaker_guard'])
            self.assertNotIn('voiceprints',s.config['profiles']['Alice'])
            sample=dict(spk_frames=140,spk=[1.,0.])
            with patch('manu.enrollment.ask',AsyncMock(side_effect=[dict(text='oui'),sample,sample,sample])) as ask:
                await enroll(local,target='Alice')
            self.assertTrue(Store(folder).config['speaker_guard'])
            texts=[c.kwargs['phrase'] for c in ask.await_args_list[1:]]
            self.assertEqual(len(set(texts)),3)
            self.assertNotIn('manu',str(texts).lower())

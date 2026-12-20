"""Repeatable tests for the end-of-speech control without a mic or a Live key."""
import asyncio
import json
import sys
import tempfile
import types
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from manu.core import Store
from manu.endpoint import Endpoint, clean_reply, split_cue, direct_cue
from manu.live import Live
from manu.local import Local
from manu.room import Room

SILENCE = bytes(3200)
VOICE = b'\x10\x02' * 1600


class ReplyCueTests(unittest.TestCase):
    def test_commands_and_verbs(self):
        for phrase in ('qui répond', 'pourquoi il ne répond', 'réponds en arabe',
                       'répète réponds', 'traduis répond', 'dis le mot réponds',
                       'elle me répond', 'tu réponds', 'donne la réponse'):
            self.assertEqual(split_cue(phrase), (phrase, False))
        for phrase, question in [('Quel temps fait il réponds', 'Quel temps fait il'),
                                 ('Pourquoi ça ? REPOND !', 'Pourquoi ça ?'),
                                 ('Paris, réponds…', 'Paris'), ('répond', '')]:
            self.assertEqual(split_cue(phrase), (question, True))

    def test_text_fallback_is_not_an_audio_trimmer(self):
        for suffix in (' Répond !', ' Réponds.', '\nREPONDS', ' Répond. Réponds.'):
            self.assertEqual(clean_reply('Voici la fin.' + suffix), 'Voici la fin.')
        self.assertEqual(clean_reply('Réponds.'), '')
        self.assertEqual(clean_reply('La mer se calme. réponds'), 'La mer se calme.')
        for text in ('Le serveur répond.', 'Personne ne répond !', 'Tu réponds ?',
                     'Il a dit « réponds ».', 'Réponds à la question.'):
            self.assertEqual(clean_reply(text), text)
        self.assertEqual(clean_reply('Réponds.', 'Répète le mot réponds'), 'Réponds.')

    def test_direct_control_word_has_duration_and_confidence(self):
        word={"word":"répond","start":2.13,"end":2.61,"conf":.59}
        self.assertTrue(direct_cue(word))
        self.assertFalse(direct_cue(dict(word,end=2.3)))
        self.assertFalse(direct_cue(dict(word,conf=.49)))
        self.assertFalse(direct_cue(dict(word,word="réponse")))

    def test_partial_question_survives_a_final_with_only_the_cue(self):
        e = Endpoint()
        r = MagicMock()
        r.AcceptWaveform.return_value = False
        r.PartialResult.return_value = '{"partial":"explique la lune réponds"}'
        r.FinalResult.return_value = '{"text":"répond"}'
        self.assertIsNone(e.decode(r, VOICE))
        self.assertIsNone(e.decode(r, SILENCE))
        self.assertEqual(e.decode(r, SILENCE), {'text':'explique la lune','forced':True})

    def test_word_split_across_clauses_is_not_a_command(self):
        e = Endpoint()
        e.cue = MagicMock()
        e.cue.matches.return_value = True
        r = MagicMock()
        r.AcceptWaveform.side_effect = [True] + [False] * 20
        r.Result.return_value = '{"text":"qui"}'
        r.PartialResult.return_value = '{"partial":"répond"}'
        r.FinalResult.return_value = '{"text":"répond"}'
        for block in [VOICE] + [SILENCE] * 9:
            self.assertIsNone(e.decode(r, block))
        self.assertEqual(e.decode(r, SILENCE), {'text':'qui répond','forced':False})
        e.cue.matches.assert_not_called()

    def test_legacy_history_is_filtered_only_when_used_as_context(self):
        with tempfile.TemporaryDirectory() as d:
            store = Store(d)
            store.add('Alice', 'utilisateur', 'Explique la lune réponds')
            store.add('Alice', 'Manu', 'Voici la lune. Réponds !')
            store.add('Alice', 'Manu', 'Le serveur répond.')
            original = store.history('Alice')
            prompt = store.prompt('Alice')
            self.assertNotIn('réponds', prompt.casefold())
            self.assertIn('Voici la lune.', prompt)
            self.assertIn('Le serveur répond.', prompt)
            self.assertEqual(store.history('Alice'), original)
            self.assertNotIn('Voici la lune.', store.prompt('Alice', private=False))


class SessionTests(unittest.IsolatedAsyncioTestCase):
    async def start_session(self, guard=False):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.store = Store(d.name)
        self.store.config.update(speaker_guard=guard, guest_memory=True, free_search=False)
        self.state = {'room': Room()}
        self.local = Local(self.store, self.state)
        self.local.say = AsyncMock()
        self.local.speech = MagicMock()
        self.local.speech.feed.return_value = None
        self.mic_audio = asyncio.Queue()
        mic = MagicMock(returncode=0)
        mic.wait = AsyncMock()
        mic.stdout.readexactly = lambda n: self.mic_audio.get()
        self.incoming, self.sent = asyncio.Queue(), asyncio.Queue()
        self.incoming.put_nowait({'setupComplete': {}})
        socket = MagicMock()

        async def receive():
            msg = await self.incoming.get()
            self.incoming.task_done()
            return json.dumps(msg)

        async def send(data):
            self.sent.put_nowait(json.loads(data))

        socket.recv, socket.send = receive, send
        context = MagicMock()
        context.__aenter__ = AsyncMock(return_value=socket)
        context.__aexit__ = AsyncMock(return_value=False)
        module = types.SimpleNamespace(connect=lambda *a, **k: context)
        self.enterContext(patch.dict(sys.modules, {'websockets':module}))
        self.enterContext(patch('manu.live.open_mic', AsyncMock(return_value=mic)))
        self.enterContext(patch('manu.endpoint.VoiceDetector.speech', return_value=None))
        self.session = asyncio.create_task(Live(self.store,self.state).session('fake','invité',self.local))
        self.addAsyncCleanup(self.close_session)
        setup = (await self.outbound())['setup']
        prompt = setup['systemInstruction']['parts'][0]['text']
        self.assertNotIn('réponds', prompt.casefold())
        self.assertIn('Le passage de parole est automatique', prompt)
        self.assertTrue(prompt.endswith('de prendre la parole.'))

    async def close_session(self):
        self.session.cancel()
        await asyncio.gather(self.session,return_exceptions=True)

    async def outbound(self):
        return await asyncio.wait_for(self.sent.get(), 3)

    async def transcript(self, *parts):
        for text in parts:
            self.incoming.put_nowait({'serverContent':{'inputTranscription':{'text':text}}})
        await asyncio.wait_for(self.incoming.join(), 3)

    async def finish(self, *parts):
        for text in parts:
            self.incoming.put_nowait({'serverContent':{'outputTranscription':{'text':text}}})
        self.incoming.put_nowait({'serverContent':{'turnComplete':True}})
        self.incoming.put_nowait({'goAway':{'timeLeft':'10s'}})
        self.assertEqual(await asyncio.wait_for(self.session, 3), 'reconnect')

    async def test_local_command_precedes_delayed_cloud_transcript(self):
        await self.start_session()
        # Sending a block and decoding it happen on opposite sides of an
        # await. Assign the result by block index before the worker starts.
        before_cue=[VOICE]*12+[SILENCE]*3
        cue={"text":"[unk] répond",
             "result":[{"word":"répond","start":.7,"end":1.1,"conf":.93}]}
        self.local.speech.feed.side_effect=[None]*len(before_cue)+[cue]
        for block in before_cue:
            self.mic_audio.put_nowait(block)
            self.assertIn("audio",(await self.outbound())["realtimeInput"])
        self.mic_audio.put_nowait(SILENCE)
        self.assertIn("audio",(await self.outbound())["realtimeInput"])
        self.assertEqual(await self.outbound(),{"realtimeInput":{"audioStreamEnd":True}})
        await self.transcript("Combien font trois plus quatre ? Réponds.")
        await self.finish("Sept.")
        self.assertEqual(self.store.history("invité")[0][1],"Combien font trois plus quatre ?")
        self.assertTrue(self.sent.empty())

    async def test_local_cue_without_question_never_forces_a_turn(self):
        await self.start_session()
        self.local.speech.feed.return_value={"text":"répond",
            "result":[{"word":"répond","start":0,"end":.4,"conf":1.}]}
        for block in [VOICE]*4+[SILENCE]*5:
            self.mic_audio.put_nowait(block)
            self.assertIn("audio",(await self.outbound())["realtimeInput"])
        await self.finish("Bonjour.")

    async def test_direct_command_split_over_packets(self):
        await self.start_session()
        await self.transcript('Explique la lu', 'ne, ré', 'ponds !')
        self.mic_audio.put_nowait(SILENCE)
        self.assertIn('audio', (await self.outbound())['realtimeInput'])
        self.mic_audio.put_nowait(SILENCE)
        self.assertEqual(await self.outbound(), {'realtimeInput':{'audioStreamEnd':True}})
        self.assertEqual(self.state['face'], 'think')
        await self.finish('Voici la lune.', ' Ré', 'ponds !')
        self.local.say.assert_awaited_once_with('Voici la lune.')
        self.assertEqual(self.store.history('invité'),
                         [('utilisateur','Explique la lune'), ('Manu','Voici la lune.')])
        self.assertNotIn('réponds', self.state['room'].context().casefold())
        self.assertTrue(self.sent.empty())

    async def test_direct_separate_cue_has_no_leading_space(self):
        await self.start_session()
        await self.transcript('Explique la lune', 'répond')
        self.mic_audio.put_nowait(SILENCE)
        self.mic_audio.put_nowait(SILENCE)
        self.assertIn('audio', (await self.outbound())['realtimeInput'])
        self.assertEqual(await self.outbound(), {'realtimeInput':{'audioStreamEnd':True}})
        await self.finish('Voici la lune.')
        self.assertEqual(self.store.history('invité')[0][1], 'Explique la lune')

    async def test_local_alarm_does_not_receive_a_cue_in_the_reminder(self):
        with tempfile.TemporaryDirectory() as d:
            store=Store(d)
            store.config['keys']=['fake']
            local=Local(store,{})
            local.speech=MagicMock()
            local.speech.feed.return_value={'text':'wesh manu rappelle moi de sortir réponds'}
            local.alarms.voice=MagicMock(return_value=None)
            mic=MagicMock(returncode=0)
            mic.stdout.readexactly=AsyncMock(return_value=VOICE)
            mic.wait=AsyncMock()
            with patch('manu.local.open_mic', AsyncMock(return_value=mic)):
                await asyncio.wait_for(local.wait(), 3)
            local.alarms.voice.assert_called_once_with('wesh manu rappelle moi de sortir','invité')
            self.assertEqual(local.state['pending_prompt'],'rappelle moi de sortir')

    async def test_direct_incomplete_transcript_does_not_close_the_mic(self):
        await self.start_session()
        await self.transcript('Réponds')
        for block in (SILENCE, SILENCE):
            self.mic_audio.put_nowait(block)
            self.assertIn('audio', (await self.outbound())['realtimeInput'])
        await self.transcript(' en arabe et réponds')
        for block in (VOICE, SILENCE, SILENCE):
            self.mic_audio.put_nowait(block)
            self.assertIn('audio', (await self.outbound())['realtimeInput'])
        await self.transcript(' à ma question.')
        await self.finish('تمام.')
        self.local.say.assert_awaited_once_with('تمام.')
        self.assertEqual(self.store.history('invité')[0][1], 'Réponds en arabe et réponds à ma question.')

    async def test_profile_sends_only_the_question(self):
        await self.start_session(guard=True)
        self.local.speech.feed.return_value = {'text':'Pourquoi le ciel est bleu réponds'}
        self.mic_audio.put_nowait(VOICE)
        turn = (await self.outbound())['clientContent']
        self.assertTrue(turn['turnComplete'])
        self.assertEqual(turn['turns'][0]['parts'], [{'text':'Pourquoi le ciel est bleu'}])
        await self.finish('Voici pourquoi. Répond.')
        self.local.say.assert_awaited_once_with('Voici pourquoi.')

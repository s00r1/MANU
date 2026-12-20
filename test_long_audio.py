"""Verify exact end-to-end playback without a sound card, microphone or API key."""
import asyncio
import base64
import hashlib
import itertools
import json
import sys
import tempfile
import types
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from manu.audio import jack_lead, jack_silence
from manu.barge import Interruption
from manu.core import Store
from manu.live import Live
from manu.local import Local
from manu.playback import Playback
from manu.scenarios import Runner


def audio(samples):
    part = {'inlineData': {'data': base64.b64encode(samples).decode(), 'mimeType': 'audio/pcm;rate=24000'}}
    return {'serverContent': {'modelTurn': {'parts': [part]}}}


COMPLETE = {'serverContent': {'turnComplete': True}}
GENERATED = {'serverContent': {'generationComplete': True}}
NOTICE = {'goAway': {'timeLeft': '10s'}}


class Sink:
    """Keep only a digest, even for several minutes of audio."""

    def __init__(self):
        self.stdin = self
        self.returncode = None
        self.output = hashlib.sha256()
        self.closed = self.killed = False
        self.started = asyncio.Event()
        self.ready = asyncio.Event()
        self.ready.set()

    def write(self, data):
        if self.closed or self.killed:
            raise BrokenPipeError
        self.output.update(data)
        self.started.set()

    async def drain(self):
        await self.ready.wait()

    def close(self):
        self.closed = True

    def kill(self):
        self.killed = True

    async def wait(self):
        if not (self.closed or self.killed):
            raise AssertionError('aplay must receive EOF before wait()')
        self.returncode = -9 if self.killed else 0
        return self.returncode


class AudioTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = Store(tmp.name)
        self.store.config.update(keys=['fake'], volume=100, alarm_volume=100, speaker_guard=False)
        self.state = {'pending_prompt': 'raconte-moi une histoire'}
        self.local = Local(self.store, self.state)
        self.local.speech = MagicMock()
        self.local.speech.feed.return_value = None
        self.local.music.command = AsyncMock(return_value=None)
        self.sink = Sink()
        self.spawn = self.enterContext(patch('asyncio.create_subprocess_exec', AsyncMock(return_value=self.sink)))
        self.enterContext(patch('manu.tempo.percent', return_value=100))
        mic = MagicMock(returncode=0)
        mic.wait = AsyncMock()
        mic.stdout.readexactly = lambda n: asyncio.sleep(.1, result=bytes(n))
        self.enterContext(patch('manu.live.open_mic', AsyncMock(return_value=mic)))

    def stream(self, events):
        messages = itertools.chain([{'setupComplete': {}}], events)
        self.received = asyncio.Event()

        async def recv():
            msg = next(messages, None)
            if msg is None:
                raise ConnectionError('network')
            if msg == COMPLETE:
                self.received.set()
            return json.dumps(msg)

        ws = MagicMock()
        ws.recv = recv
        ws.send = AsyncMock()
        conn = MagicMock()
        conn.__aenter__ = AsyncMock(return_value=ws)
        conn.__aexit__ = AsyncMock(return_value=False)
        self.enterContext(patch.dict(sys.modules, {'websockets': types.SimpleNamespace(connect=lambda *a, **k: conn)}))
        return ws

    async def session(self):
        return await Live(self.store, self.state).session('fake', 'invité', self.local)

    def assert_played(self, samples):
        expected = hashlib.sha256(jack_lead(24000))
        for chunk in samples:
            expected.update(chunk)
        expected.update(jack_silence(24000))
        self.assertEqual(self.sink.output.digest(), expected.digest())
        self.assertTrue(self.sink.closed)
        self.assertFalse(self.sink.killed)
        self.assertNotIn('speech_player', self.state)
        self.spawn.assert_awaited_once()

    async def test_five_minutes_backpressure_and_final_single_sample(self):
        # More than three times the capacity. No duration cap or dropped packets.
        one_second = bytes(range(240)) * 200
        last = b'\x11\x33'
        self.stream(itertools.chain(itertools.repeat(audio(one_second), 300),
                                    [NOTICE, audio(last), COMPLETE]))
        self.assertEqual(await self.session(), 'reconnect')
        self.assert_played(itertools.chain(itertools.repeat(one_second, 300), [last]))

    async def test_network_can_finish_before_player_and_no_early_listening(self):
        self.sink.ready.clear()
        self.stream([audio(bytes(9600)), NOTICE, COMPLETE])
        task = asyncio.create_task(self.session())
        await asyncio.wait_for(self.received.wait(), 3)
        await asyncio.wait_for(self.sink.started.wait(), 3)
        self.assertEqual(self.state['face'], 'talk')
        self.assertFalse(task.done())
        self.sink.ready.set()
        await task
        self.assert_played([bytes(9600)])

    async def test_lost_connection_drains_received_pcm_without_replay(self):
        self.stream([audio(bytes(48000))])
        with self.assertRaises(ConnectionError):
            await self.session()
        self.assert_played([bytes(48000)])
        self.assertNotIn('pending_prompt', self.state)

    async def test_generation_complete_flushes_before_late_turn_ack(self):
        # A 71 s response can arrive in 16 s. In a fast/null sink, waiting for
        # the server's real-time estimate used to exhaust the 45 s timeout.
        chunk = bytes(48000)
        self.store.config['guest_memory'] = True
        self.local.say = AsyncMock(return_value=True)

        def events():
            yield from itertools.repeat(audio(chunk), 71)
            yield GENERATED
            self.assert_played(itertools.repeat(chunk, 71))
            self.assertEqual(self.state['face'], 'listen')
            yield {'serverContent': {'inputTranscription': {'text': 'question suivante'}}}
            yield COMPLETE
            yield {'serverContent': {'inputTranscription': {'text': ' et son complément'}}}
            yield {'serverContent': {'outputTranscription': {'text': 'Voilà.'}, 'generationComplete': True}}
            yield COMPLETE
            yield NOTICE

        self.stream(events())
        self.assertEqual(await self.session(), 'reconnect')
        self.local.say.assert_awaited_once_with('Voilà.')
        self.assertIn('question suivante et son complément', str(self.store.history('invité')))

    async def test_explicit_stop_discards_backlog_immediately(self):
        self.sink.ready.clear()
        self.stream([audio(bytes(48000)), COMPLETE])
        task = asyncio.create_task(self.session())
        await asyncio.wait_for(self.sink.started.wait(), 3)
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await asyncio.wait_for(task, 2)
        self.assertTrue(self.sink.killed)
        self.assertNotIn('speech_player', self.state)
        self.assertNotIn('pending_prompt', self.state)

    async def test_interrupted_turn_does_not_play_or_synthesize_tail(self):
        self.local.say = AsyncMock()
        self.stream([audio(bytes(48000)), {'serverContent': {
            'interrupted': True, 'outputTranscription': {'text': 'fin annulée'}}}, NOTICE])
        self.assertEqual(await self.session(), 'reconnect')
        self.assertTrue(self.sink.killed)
        self.local.say.assert_not_awaited()

    async def test_direct_full_duplex_can_interrupt_after_generation(self):
        self.store.config.update(full_duplex=True, guest_memory=True)
        self.sink.ready.clear()
        self.stream([audio(bytes(48000)), GENERATED,
                     {'serverContent': {'interrupted': True}}, COMPLETE,
                     {'serverContent': {'inputTranscription': {'text': 'attends un instant'}}}, NOTICE])
        self.assertEqual(await asyncio.wait_for(self.session(), 3), 'reconnect')
        self.assertTrue(self.sink.killed)
        self.assertNotIn('speech_player', self.state)
        self.assertIn('attends un instant', str(self.store.history('invité')))

    def test_reference_is_bounded_even_on_null_sink(self):
        with patch('manu.barge.ct.CDLL', side_effect=OSError):
            gate = Interruption()
        for i in range(60):
            gate.push(bytes([i]) * 48000)
        self.assertEqual(len(gate.reference), gate.MAX_REFERENCE)
        self.assertEqual(gate.reference[-1], 59)

    async def test_complete_text_fallback_beyond_1200_characters(self):
        text = 'Toute cette histoire est à lire. ' * 150 + 'Dernier mot.'
        self.local.say = AsyncMock(return_value=True)
        self.stream([NOTICE, {'serverContent': {'outputTranscription': {'text': text}, 'turnComplete': True}}])
        await self.session()
        self.local.say.assert_awaited_once_with(text)

    async def test_local_say_streams_over_a_minute_in_original_language(self):
        chunk = b'\x33\x11' * 24000
        ws = self.stream(itertools.chain(itertools.repeat(audio(chunk), 75), [GENERATED]))
        text = 'Érase una vez. ' * 120 + 'Fin.'
        self.assertTrue(await self.local.say(text))
        setup, query = [json.loads(c.args[0]) for c in ws.send.await_args_list]
        self.assertNotIn('uniquement en français', setup['setup']['systemInstruction']['parts'][0]['text'])
        self.assertIn(text, query['clientContent']['turns'][0]['parts'][0]['text'])
        self.assert_played(itertools.repeat(chunk, 75))

    async def test_unverified_news_stays_silent(self):
        self.store.config.update(free_search=False, search=True)
        self.stream([audio(bytes(48000)), COMPLETE])
        self.assertFalse(await Runner(self.store, self.state, self.local).cloud('invité', 'news', 'sport'))
        self.spawn.assert_not_awaited()

    async def test_sonic_tail_precedes_final_silence(self):
        player = Playback(self.store.config, self.state, 'invité')
        with patch.object(player.tempo, 'feed', side_effect=[b'\x30\x00', b'\x40\x00']) as feed:
            await player.start()
            await player.feed(bytes(100))
            await player.finish()
            feed.assert_called_with(final=True)
        self.assert_played([b'\x30\x00\x40\x00'])

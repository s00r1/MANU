"""Exercise Live media routing and cancellation without a device or network."""
import asyncio
import json
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

import test_long_audio as audio
from manu.core import Store
from manu.main import App


SONG = {'action': 'play', 'source': 'youtube', 'query': 'Stromae Papaoutai'}


def play_call():
    return {'toolCall': {'functionCalls': [
        {'id': 'song-1', 'name': 'manu_media', 'args': SONG}
    ]}}


class YouTubeLiveTests(unittest.IsolatedAsyncioTestCase):
    # Share the fake microphone, websocket and PCM sink without inheriting tests.
    stream = audio.AudioTests.stream
    session = audio.AudioTests.session

    def setUp(self):
        audio.AudioTests.setUp(self)
        self.store.config['free_search'] = False
        self.state['pending_prompt'] = 'Mets Papaoutai de Stromae sur YouTube'
        self.local.music.act = AsyncMock(return_value={'ok': True, 'playing': True})

    async def test_song_waits_for_spoken_response_to_finish(self):
        async def start(args):
            self.assertEqual(self.sink.returncode, 0)
            self.assertNotIn('speech_player', self.state)
            return {'ok': True, 'playing': True}

        self.local.music.act.side_effect = start
        self.sink.ready.clear()
        ws = self.stream([play_call(), audio.audio(bytes(48000)), audio.COMPLETE])
        task = asyncio.create_task(self.session())
        try:
            await asyncio.wait_for(self.received.wait(), 3)
            await asyncio.wait_for(self.sink.started.wait(), 3)
            self.local.music.act.assert_not_awaited()
            responses = [json.loads(call.args[0]) for call in ws.send.await_args_list]
            reply, = [item['toolResponse'] for item in responses if 'toolResponse' in item]
            result, = reply['functionResponses']
            self.assertEqual(result['id'], 'song-1')
            self.assertTrue(result['response']['pending'])
        finally:
            self.sink.ready.set()
            outcome = await asyncio.wait_for(task, 3)
        self.assertEqual(outcome, 'music')
        self.local.music.act.assert_awaited_once_with(SONG)

    async def test_interrupt_drops_song_even_on_next_completed_turn(self):
        self.stream([play_call(), {'serverContent': {'interrupted': True}}, audio.COMPLETE,
                     audio.audio(bytes(4800)), audio.COMPLETE, audio.NOTICE])
        self.assertEqual(await asyncio.wait_for(self.session(), 3), 'reconnect')
        self.local.music.act.assert_not_awaited()

    async def test_cancelled_tool_call_drops_pending_song(self):
        self.stream([play_call(), {'toolCallCancellation': {'ids': ['other', 'song-1']}},
                     audio.COMPLETE, audio.NOTICE])
        self.assertEqual(await asyncio.wait_for(self.session(), 3), 'reconnect')
        self.local.music.act.assert_not_awaited()

    async def test_explicit_direct_request_still_plays_if_gemini_only_acknowledges(self):
        self.stream([audio.audio(bytes(4800)), audio.COMPLETE, audio.NOTICE])
        self.assertEqual(await asyncio.wait_for(self.session(),3),'music')
        self.local.music.act.assert_awaited_once_with(dict(action='play',source='youtube',query='papaoutai de stromae'))

    async def test_unrelated_cancellation_keeps_pending_song(self):
        self.stream([play_call(), {'toolCallCancellation': {'ids': ['other']}},
                     audio.COMPLETE, audio.NOTICE])
        self.assertEqual(await asyncio.wait_for(self.session(), 3), 'music')
        self.local.music.act.assert_awaited_once_with(SONG)


class TuningButtonTests(unittest.IsolatedAsyncioTestCase):
    async def test_k3_cancels_tuning_before_player_starts(self):
        entered = asyncio.Event()

        async def blocked(*args):
            entered.set()
            await asyncio.Event().wait()

        with tempfile.TemporaryDirectory() as path, patch('manu.main.Live.run', AsyncMock()):
            app = App(Store(path))
            music = app.state['music']
            music._play = blocked
            app.state.update(face='sleep', pending_prompt=SONG['query'])
            app.live = task = asyncio.create_task(music.play(SONG['query']))
            try:
                await asyncio.wait_for(entered.wait(), 3)
                self.assertTrue(music.tuning)
                self.assertFalse(music.playing)
                await asyncio.wait_for(app.action(3), 3)
                self.assertTrue(task.cancelled())
                self.assertFalse(music.tuning)
                self.assertFalse(app.state.get('manual_wake'))
                self.assertNotIn('pending_prompt', app.state)
            finally:
                await app.stop()

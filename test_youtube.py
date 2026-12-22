import asyncio
import json
import sys
import tempfile
import types
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from manu import youtube
from manu.core import Store
from manu.local import Local, Music, MEDIA_TOOL
from manu.radio import listen

AUDIO = 'https://rr1.example.googlevideo.com/videoplayback?temporary=1'
TERM = 'papaoutai de stromae'
ORIGINAL = dict(id='ABCDEFGHIJK', title='Stromae - Papaoutai (Official Video)')


class SongQuery(unittest.TestCase):
    def test_voice_commands_and_vosk_transcripts(self):
        for phrase in ('Fais-moi écouter Papaoutai de Stromae sur YouTube.',
                       'Peux-tu me mettre sur YouTube la chanson Papaoutai de Stromae ?',
                       'Je voudrais écouter Papaoutai de Stromae sur You Tube',
                       'Sur YouTube, joue Papaoutai de Stromae',
                       'Mais moi le titre Papaoutai de Stromae sur Youtube',
                       'Lance sur YouTube Papaoutai de Stromae s’il te plaît'):
            self.assertEqual(youtube.request(phrase),TERM,phrase)
        for phrase in ('fais moi écouter papa ou tes de stromae sur youtube',
                       'moi écouter papa ou tes de stromae œil sur youtube',
                       'fais-moi écouter papa ou des de stromae sur youtube'):
            term=youtube.request(phrase)
            self.assertEqual(youtube.ranked([ORIGINAL],term),[ORIGINAL['id']])
        self.assertEqual(youtube.request('mets-moi une chanson sur Youtube'),'')
        self.assertEqual(youtube.request('Joue 밤양갱 sur YouTube'),'밤양갱')
        self.assertEqual(youtube.request('Joue Dans ma rue sur YouTube'),'dans ma rue')

    def test_no_accidental_song_request(self):
        for phrase in ('Ne mets pas ça sur YouTube','Raconte-moi l’histoire de YouTube',
                       'Mets la radio', 'Cherche des infos sur YouTube', 'Stop YouTube',
                       'Joue Papaoutai sur YouTube dans cinq minutes',
                       'Mets YouTube demain à midi', 'Combien de vues a ce titre sur YouTube ?'):
            self.assertIsNone(youtube.request(phrase),phrase)

    def test_selection_checks_title_artist_and_version(self):
        rows=[dict(id='aaaaaaaaaaa',title='Stromae - Papaoutai (live)'),
              dict(id='bbbbbbbbbbb',title='Papaoutai par Stromae',is_live=True),
              dict(id='ccccccccccc',title='Papaoutai de Stromae',availability='private'),
              dict(id='ddddddddddd',title='Stromae - Formidable'),
              dict(id='eeeeeeeeeee',title='Stromae - Papaoutai karaoke'),
              dict(id='https://invalid',title='Stromae Papaoutai'),
              ORIGINAL]
        self.assertEqual(youtube.ranked(rows,TERM)[0],ORIGINAL['id'])
        self.assertEqual(youtube.ranked(rows,'Stromae Papaoutai live'),['aaaaaaaaaaa'])
        self.assertEqual(youtube.ranked(rows,'Papaoutai karaoké'),['eeeeeeeeeee'])
        self.assertEqual(youtube.ranked(rows,'Titanium de David Guetta'),[])
        self.assertEqual(youtube.ranked(rows,'Diamonds de Stromae'),[])
        self.assertEqual(youtube.ranked(rows,'Papaoutai de Queen'),[])

    def test_worker_accepts_only_public_youtube_audio(self):
        self.assertTrue(youtube.stream_url(AUDIO))
        for value in (None,'file:///etc/hosts','https://127.0.0.1/videoplayback',
                      'https://fakegooglevideo.com/videoplayback',
                      'https://u@r.googlevideo.com/videoplayback',
                      'https://rr.googlevideo.com:123/videoplayback',
                      'https://rr.googlevideo.com/playlist.m3u8', AUDIO+'\n'):
            self.assertFalse(youtube.stream_url(value))
        for value in ('--exec=oops','file:///etc/passwd','https://example.com','x'*500,None,''):
            self.assertFalse(youtube.query(value))

    def test_worker_skips_unavailable_result_without_downloading(self):
        engine=MagicMock()
        engine.return_value.__enter__.return_value=engine
        second=dict(id='BBBBBBBBBBB',title='Stromae - Papaoutai')
        engine.extract_info.side_effect=[{'entries':[ORIGINAL,second]},OSError('unavailable'),
                                         dict(second,url=AUDIO,acodec='opus')]
        with patch.dict(sys.modules,{'yt_dlp':types.SimpleNamespace(YoutubeDL=engine),
                                    'yt_dlp.utils':types.SimpleNamespace(DownloadError=OSError)}):
            self.assertEqual(youtube.extract(TERM),dict(title=second['title'],url=AUDIO))
        self.assertEqual(engine.extract_info.call_count,3)
        for call in engine.extract_info.call_args_list:
            self.assertFalse(call.kwargs['download'])
            self.assertTrue(call.args[0].startswith(('ytsearch6:','https://www.youtube.com/watch?v=')))


class SongPlayback(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        path=tempfile.TemporaryDirectory()
        self.addCleanup(path.cleanup)
        self.store=Store(path.name)
        self.music=Music(self.store)
        self.channel=self.enterContext(patch('manu.local.Channel')).return_value
        self.channel.proc.returncode=None
        self.channel.start=AsyncMock()
        self.channel.volume=AsyncMock()
        self.channel.close=AsyncMock()
        self.enterContext(patch('manu.world.public_stream',return_value=True))
        self.resolve=self.enterContext(patch('manu.youtube.resolve',AsyncMock(
            return_value=dict(url=AUDIO,title=ORIGINAL['title']))))

    async def test_local_play_volume_and_stop(self):
        m=self.music
        m.offers=[('a','b',False)]
        self.assertEqual(await m.command('Fais-moi écouter Papaoutai de Stromae sur YouTube'),'playing')
        self.resolve.assert_awaited_once_with(TERM)
        self.channel.start.assert_awaited_once_with(AUDIO,self.store.config['speaker'],55,remote=True)
        self.assertFalse(m.offers)
        self.assertEqual(m.source,'youtube')
        self.assertTrue(m.playing)
        self.assertFalse(m.tuning)
        self.assertNotIn(AUDIO,str(await m.act({'action':'status'})))
        await m.command('monte le son')
        self.channel.volume.assert_awaited_with(65)
        recognizer=MagicMock()
        recognizer.Result.return_value=json.dumps({'text':'wesh manu arrête youtube'})
        text=listen(recognizer,b'')
        self.assertEqual(await m.command(text),'stopped')
        self.channel.close.assert_awaited_once()
        self.assertFalse(m.playing)

    async def test_gemini_tool_and_no_radio_on_failure(self):
        props=MEDIA_TOOL['parameters']['properties']
        self.assertIn('youtube',props['source']['enum'])
        self.channel.start.side_effect=ConnectionError()
        with patch('manu.world.search') as radio:
            result=await self.music.act(dict(action='play',source='youtube',query=TERM))
            radio.assert_not_called()
        self.assertFalse(result['ok'])
        self.assertIn('YouTube',result['message'])
        self.assertFalse(self.music.playing)
        self.assertFalse(self.music.tuning)
        self.channel.close.assert_awaited_once()
        self.resolve.return_value={'error':youtube.NO_MATCH}
        self.assertEqual(await self.music.command('Joue Spirales sur Youtube'),'youtube_error')
        self.assertEqual(self.music.youtube_error,youtube.NO_MATCH)

    async def test_song_eof_never_prompts_for_a_radio(self):
        await self.music.play_youtube(TERM)
        self.channel.proc.returncode=0
        self.store.config['keys']=['fake']
        state={'music':self.music,'speech_engine':MagicMock()}
        local=Local(self.store,state)
        mic=MagicMock(returncode=0)
        mic.wait=AsyncMock()
        mic.stdout.readexactly=AsyncMock(side_effect=[bytes(3200),EOFError])
        local.speech.feed.return_value=None
        with patch('manu.local.open_mic',AsyncMock(return_value=mic)), self.assertRaises(EOFError):
            await local.wait()
        self.assertNotIn('pending_prompt',state)
        self.assertEqual(state['face'],'sleep')
        self.assertIsNone(self.music.current)
        self.channel.close.assert_awaited_once()


class WorkerLifetime(unittest.IsolatedAsyncioTestCase):
    async def test_cancel_and_timeout_reap_resolver(self):
        for cancel in (False,True):
            ready=asyncio.Event()
            async def block(data):
                ready.set()
                await asyncio.Event().wait()
            proc=MagicMock(returncode=None)
            proc.communicate=block
            proc.wait=AsyncMock()
            with patch('asyncio.create_subprocess_exec',AsyncMock(return_value=proc)):
                task=asyncio.create_task(youtube.resolve(TERM,timeout=10 if cancel else .03))
                await asyncio.wait_for(ready.wait(),1)
                if cancel:
                    task.cancel()
                    with self.assertRaises(asyncio.CancelledError):await task
                else:
                    self.assertEqual(await task,{'error':youtube.TIMEOUT})
            proc.kill.assert_called_once()
            proc.wait.assert_awaited_once()

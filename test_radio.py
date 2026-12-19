import tempfile
import unittest
from unittest.mock import AsyncMock, MagicMock, patch
from manu.core import Store
from manu.local import Music, normalize
from manu.radio import control, heard, FRENCH, Channel


class RadioTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        path=tempfile.TemporaryDirectory()
        self.addCleanup(path.cleanup)
        self.store=Store(path.name)
        self.music=Music(self.store)

    async def test_choice(self):
        self.music.play=AsyncMock(return_value=True)
        for q in ('mets la radio','mets de la musique française','musique français à ton choix',
                  'mets moi une radio de chansons françaises','je veux écouter la radio'):
            self.assertEqual(await self.music.command(q),'playing',q)
            self.music.play.assert_awaited_with(FRENCH)
        self.assertIsNone(await self.music.command('mets la radio dans 5 minutes'))

    async def test_controls(self):
        m=self.music
        m.channel=AsyncMock()
        m.proc=MagicMock(returncode=None)
        voice=self.store.config['volume']
        await m.command('monte le son')
        m.channel.volume.assert_awaited_with(65)
        await m.command('baisse le volume')
        m.channel.volume.assert_awaited_with(55)
        self.assertEqual(voice,self.store.config['volume'])
        await m.command('passe en mode franco arabe')
        self.assertIn('wallah',self.store.prompt('invité'))
        await m.command('parle en anglais')
        self.assertIn('Réponds en anglais',self.store.prompt('invité'))
        await m.command('parle plus grave')
        self.assertTrue(m.playing)
        self.assertEqual(await m.command('coupe la radio'),'stopped')
        self.assertFalse(m.playing)
        await m.command('baisse le son')
        self.assertEqual(Store(self.store.path).config['volume'],voice-10)

    async def test_stream_error(self):
        with patch.object(Channel,'start',AsyncMock(side_effect=ConnectionError)) as start:
            self.assertFalse(await self.music.play('Chante France'))
            self.assertEqual(start.await_count,2)
            self.assertFalse(self.music.playing)

    async def test_grammar(self):
        for phrase in ('arrête la radio','monte le son','baisse le volume','parle en anglais','parle plus grave','passe en mode franco arabe'):
            self.assertIsNotNone(control(normalize(heard('[unk] '+phrase+' [unk]'))),phrase)
        self.assertIsNone(control('ne coupe pas la radio'))
        self.assertIsNone(control('mets la radio'))

    def test_address(self):
        from manu.radio import listen, COMMANDS
        import json
        r=MagicMock()
        r.AcceptWaveform.return_value=False
        for text,expected in [('manu',''),('coupe la radio',''),('wesh manu','manu'),
                              ('wesh manu baisse le fort','baisse le son'),
                              ('manu coupe la radio','coupe la radio')]:
            r.PartialResult.return_value=json.dumps({'partial':text})
            self.assertEqual(listen(r,b''),expected)
        for cmd in COMMANDS:self.assertTrue(control(normalize(cmd)),cmd)

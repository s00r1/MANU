import tempfile,unittest
from unittest.mock import AsyncMock,MagicMock,patch
from manu.main import App
from manu.core import Store
from manu.world import public_stream,filters,simple_query
from manu.radio import Channel


class WorldTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        path=tempfile.TemporaryDirectory()
        self.addCleanup(path.cleanup)
        self.store=Store(path.name)
        self.app=App(self.store)
        self.music=self.app.state['music']

    def test_filters(self):
        self.assertEqual(filters({'countrycode':'ar','language':'Spanish','tag':'tango','other':'hello'}),
                         {'countrycode':'AR','language':'spanish','tag':'tango'})
        self.assertEqual(simple_query('jazz du japon'),{'tag':'jazz','countrycode':'JP'})
        self.assertEqual(simple_query('en arabe du maroc'),{'language':'arabic','countrycode':'MA'})
        self.assertEqual(simple_query('tango argentin'),{})
        for url in ('file:///etc/hosts','http://127.0.0.1/','http://[::1]/','http://10.0.0.1','http://user@192.168.1.1'):
            self.assertFalse(public_stream(url))

    async def test_buttons(self):
        self.music.proc=MagicMock(returncode=None)
        channel=self.music.channel=AsyncMock()
        with patch('manu.main.command',AsyncMock()) as cmd:
            await self.app.action(1)
            channel.volume.assert_awaited_with(45)
            await self.app.action(2)
            channel.volume.assert_awaited_with(55)
            self.assertIsNone(self.app.iface)
            self.assertFalse(self.app.state.get('manual_wake'))
            cmd.assert_not_awaited()
            await self.app.action(3)
            self.assertFalse(self.music.playing)
            await self.app.stop()

    async def test_voice_volume(self):
        m=self.music
        m.proc=MagicMock(returncode=None)
        m.channel=AsyncMock()
        self.assertEqual(await m.command('baisse ta voix'),'voice')
        self.assertEqual(self.store.config['volume'],60)
        m.channel.volume.assert_not_awaited()
        await m.command('monte le son')
        m.channel.volume.assert_awaited_with(65)
        await m.command('mets ta voix à 30 pour cent')
        self.assertEqual(Store(self.store.path).config['volume'],30)
        await m.command('parle moins fort')
        self.assertEqual(self.store.config['volume'],20)
        await m.command('augmente le volume de ta voix')
        self.assertEqual(self.store.config['volume'],30)

    async def test_remote_retry(self):
        def start(channel,*args,**kwargs):
            channel.proc=MagicMock(returncode=None)
        attempts=[]
        async def open_channel(channel,url,*args,**kwargs):
            attempts.append(url)
            if len(attempts)==1:raise ConnectionError
            start(channel)
        with patch('manu.world.search',return_value=[('A','https://a'),('B','https://b')]) as lookup,patch('manu.world.public_stream',return_value=True),patch.object(Channel,'start',open_channel):
            self.assertEqual(await self.music.command('mets une radio jazz du japon'),'playing')
            lookup.assert_called_once_with({'tag':'jazz','countrycode':'JP'})
            self.assertEqual(self.music.current,'B')
            self.assertFalse(self.music.tuning)

    async def test_french_rap_and_alternative(self):
        m=self.music
        with patch.object(m,'_attempt',AsyncMock(return_value=False)) as start:
            self.assertEqual(await m.command('mets une radio de rap français'),'propose')
            picks=start.await_args.args[0]
            self.assertIn('Rap FR',picks[0][0])
            self.assertEqual(len(picks),3)
            self.assertIn('Skyrock',m.suggest())
            start.return_value=True
            self.assertEqual(await m.command('oui vas-y'),'playing')
            self.assertEqual(start.await_args.args[0][0][0],'Skyrock')
            self.assertIsNone(await m.command('oui'))

    async def test_alternative_declined(self):
        m=self.music
        with patch('manu.world.search',return_value=[]):
            result=await m.act({'action':'play','tag':'tango','countrycode':'AR'})
            self.assertFalse(result['ok'])
            self.assertIn('FIP',result['message'])
            self.assertEqual(await m.command('une autre'),'propose')
            self.assertIn('Chante France',m.suggest())
            self.assertEqual(await m.command('non merci'),'declined')
            self.assertIsNone(await m.command('oui'))

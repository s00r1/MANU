import asyncio, datetime as dt, json, tempfile, unittest, urllib.request, urllib.error, urllib.parse, http.cookiejar
from pathlib import Path
from unittest.mock import AsyncMock, patch
from manu.core import Store, KeyPool
from manu.alarms import Alarms
from manu.local import wake_request, Music
from manu.reliability import Calls, classify
from manu.diagnostics import report
from manu.portal import create_portal

class DeepTests(unittest.TestCase):
    def test_long_memory_and_profile_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.add('Alice','utilisateur','Une longue conversation avec beaucoup de mots avant le sujet principal qui est caché au fond du texte : hélicoptère');s.add('Bob','utilisateur','hélicoptère secret Bob')
            for i in range(45):s.add('Alice','Manu',f'conversation ordinaire {i}')
            s=Store(d);r=s.memory.search('Alice','helicoptere');self.assertEqual(len(r),1);self.assertIn('hélicoptère',r[0]['texte']);self.assertNotIn('Bob',str(r));s.clear('Alice');self.assertEqual(s.memory.search('Alice','helicoptere'),[])
    def test_memory_fact_and_forget(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.remember('Alice','Je préfère le jazz');s.memory.put('Alice','Je préfère le jazz');s.memory.put('Bob','Rock');fact=s.memory.list('Alice')[0];self.assertEqual(len(s.memory.list('Alice')),1);self.assertFalse(s.memory.forget('Bob',fact[0]));self.assertTrue(s.memory.forget('Alice',fact[0]));self.assertNotIn('jazz',s.prompt('Alice'));self.assertFalse(s.memory.put('invité','secret'))
    def test_corrupt_config(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d,'settings.json').write_text('{oops');s=Store(d);self.assertEqual(s.config['name'],'Manu');self.assertEqual(len(list(Path(d).glob('settings.corrupt.*.json'))),1)
    def test_weekdays(self):
        with tempfile.TemporaryDirectory() as d:
            now=[dt.datetime(2026,12,18,8,tzinfo=dt.timezone.utc).timestamp()];s=Store(d);a=Alarms(s,{},lambda:now[0]);r=a.create('Alice','Travail',hour=7,weekdays=[0,1,2,3,4]);self.assertEqual(dt.datetime.fromtimestamp(r['due'],dt.timezone.utc).weekday(),0);now[0]=r['due'];row=a.tick()[0];self.assertEqual(row['weekdays'],[0,1,2,3,4]);a.stop();self.assertEqual(dt.datetime.fromtimestamp(a.list()[0]['due'],dt.timezone.utc).weekday(),1)
            with self.assertRaises(ValueError):a.create('Alice','Test',seconds=10,weekdays=[1])
    def test_wake_command(self):
        self.assertEqual(wake_request('Wesh wesh, quelle heure est-il ?', 'wesh wesh'),'quelle heure est il');self.assertEqual(wake_request('Salut Manu','wesh wesh'),'');self.assertEqual(wake_request('Manu raconte une histoire','wesh wesh'),'raconte une histoire')
    def test_classify(self):
        self.assertEqual(classify(RuntimeError('RESOURCE_EXHAUSTED')),'quota');self.assertEqual(classify(RuntimeError('UNAUTHENTICATED')),'auth');self.assertEqual(classify(RuntimeError('INVALID_ARGUMENT')),'config');self.assertEqual(classify(ConnectionError()),'network')
    def test_diagnostics_no_secrets(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['keys']=['secret-api'];s.config['wifi_password']='secret-wifi';p=KeyPool(s.config['keys']);p.choose();r=report(s,{'key_pool':p});self.assertNotIn('secret',json.dumps(r));self.assertEqual(r['version'],__import__('manu').__version__);self.assertTrue(r['clés'][0]['active'])
    def test_portal_diagnostic_auth_and_lockout(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);server=create_portal(s,{},'127.0.0.1',0);url=f'http://127.0.0.1:{server.server_port}';client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            try:
                with self.assertRaises(urllib.error.HTTPError) as err:client.open(url+'/diagnostics')
                self.assertEqual(err.exception.code,403)
                client.open(url+'/login',urllib.parse.urlencode({'password':s.ap_password}).encode()).read();self.assertIn('Diagnostic MANU',client.open(url+'/diagnostics').read().decode())
                for i in range(4):
                    with self.assertRaises(urllib.error.HTTPError) as err:client.open(url+'/login',b'password=wrong')
                    self.assertEqual(err.exception.code,403)
                with self.assertRaises(urllib.error.HTTPError) as err:client.open(url+'/login',b'password=wrong')
                self.assertEqual(err.exception.code,429)
            finally:server.shutdown();server.server_close()
class AsyncDeepTests(unittest.IsolatedAsyncioTestCase):
    async def test_duplicate_actions(self):
        now=[0.];calls=Calls(lambda:now[0]);fn=AsyncMock(return_value={'ok':True,'id':4});a={'name':'manu_alarm','id':'a','args':{'action':'set_relative','seconds':60}}
        self.assertEqual(await calls.run(a,fn),{'ok':True,'id':4});await calls.run(a,fn);await calls.run({**a,'id':'b'},fn);self.assertEqual(fn.await_count,1)
        self.assertFalse((await calls.run({**a,'args':{'action':'set_relative','seconds':9}},fn))['ok']);now[0]=16;await calls.run({**a,'id':'c'},fn);self.assertEqual(fn.await_count,2)
    async def test_media_tool(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);m=Music(s);m.play=AsyncMock(return_value=False);self.assertIn('RTL2',(await m.act({'action':'list'}))['catalogue']);self.assertFalse((await m.act({'action':'play','query':'inconnu'}))['ok']);self.assertFalse((await m.act({'action':'status'}))['playing'])

import unittest, tempfile, subprocess, asyncio, http.cookiejar, urllib.request, urllib.parse, re
from unittest.mock import patch, AsyncMock
from manu.audio import physical_devices,audio_choices
from manu.core import KeyPool,shared_pool,edit_keys,Store
from manu.reliability import classify,retry_delay
from manu.portal import create_portal
from manu.live import Live

class NanoNeoTests(unittest.TestCase):
    def test_audio_routes(self):
        raw='card 0: Codec [H3 Audio Codec], device 0: Analog PCM [Analog PCM]\ncard 1: USB [USB Audio], device 0: USB Audio [USB Audio]\ncard 2: HDMI [HDMI], device 0: HDMI [HDMI]\n'
        with patch('manu.audio.subprocess.run',return_value=subprocess.CompletedProcess([],0,raw,'')):
            d=physical_devices('aplay','/nonexistent')
            self.assertEqual(d['plughw:CARD=Codec,DEV=0']['kind'],'jack')
            self.assertIn('Jack',d['plughw:CARD=Codec,DEV=0']['label'])
            self.assertEqual(d['plughw:CARD=USB,DEV=0']['kind'],'usb')
            self.assertEqual(d['plughw:CARD=HDMI,DEV=0']['kind'],'other')
            self.assertIn('Micro USB',physical_devices('arecord','/nonexistent')['plughw:CARD=USB,DEV=0']['label'])
    def test_keys_edit(self):
        self.assertEqual(edit_keys(['a','b'],'b\nc','append'),['a','b','c'])
        self.assertEqual(edit_keys(['a','b'],'c','replace'),['c'])
        self.assertEqual(edit_keys(['a','b'],'','append',[1]),['b'])
        self.assertEqual(edit_keys(['a'],'','clear'),[])
    def test_pool_shared(self):
        t=[0];p=KeyPool(['a','b'],lambda:t[0]);state={'key_pool':p}
        self.assertEqual(p.choose(),'a');p.quota('a',90);self.assertEqual(p.choose(),'b')
        q=shared_pool(state,['a','b','c']);self.assertEqual(q.choose(),'b')
        self.assertEqual(q.status()[0]['retry_seconds'],90)
        q.quota('b');self.assertEqual(q.choose(),'c');q.disable('c');self.assertIsNone(q.choose())
        t[0]=91;self.assertEqual(q.choose(),'a');q.quota('a')
        self.assertEqual(q.status()[0]['retry_seconds'],600)
    def test_retry_after(self):
        class E(Exception):pass
        e=E('HTTP error');e.response=type('Response',(),{'status_code':429,'headers':{'Retry-After':'120'}})()
        self.assertEqual(classify(e),'quota');self.assertEqual(retry_delay(e),120)
        self.assertEqual(retry_delay(RuntimeError("{'retryDelay': '34.5s'}")),34.5)
        self.assertEqual(classify(RuntimeError("{'code': 429}")),'quota')
    def test_portal_routes_and_keys(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(d);s.config['keys']=['old-secret'];state={}
            server=create_portal(s,state,'127.0.0.1',0);url=f'http://127.0.0.1:{server.server_port}'
            client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            def post(path,data):return client.open(url+path,urllib.parse.urlencode(data).encode()).read().decode()
            def choices(cmd):
                return {'default':'Automatique','plughw:CARD=USB,DEV=0':'Micro USB' if cmd=='arecord' else 'Enceinte USB','plughw:CARD=Codec,DEV=0':'Jack 3,5 mm'}
            try:
                with patch('manu.portal.audio_choices',side_effect=choices):
                    post('/login',{'password':s.ap_password});page=client.open(url).read().decode()
                    self.assertIn('Jack 3,5 mm',page);self.assertIn('Micro USB',page);self.assertNotIn('old-secret',page)
                    csrf=re.search('name="csrf" value="([^"]+)"',page)[1]
                    post('/save',{'csrf':csrf,'selected_profile':'invité','keys':'new-secret','keys_mode':'append','mic':'plughw:CARD=USB,DEV=0','speaker':'plughw:CARD=Codec,DEV=0'})
                    self.assertEqual(s.config['keys'],['old-secret','new-secret'])
                    self.assertEqual(Store(d).config['speaker'],'plughw:CARD=Codec,DEV=0')
                    post('/save',{'csrf':csrf,'selected_profile':'invité','remove_key_1':'on','keys_mode':'append','speaker':'invalid'})
                    self.assertEqual(s.config['keys'],['new-secret'])
                    self.assertEqual(s.config['speaker'],'plughw:CARD=Codec,DEV=0')
            finally:server.shutdown();server.server_close()

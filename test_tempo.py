import math
import tempfile
import unittest
from array import array
from manu.core import Store
from manu.personality import PRESETS
from manu.tempo import OFFSETS,Tempo,library,percent
from manu.settings_api import update


class TempoTests(unittest.TestCase):
    def test_choices(self):
        for key,options in OFFSETS.items():
            self.assertEqual(set(options),set(PRESETS[key][1]))

    def test_memory(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Store(folder)
            self.assertEqual(percent(s.config,'guest'),109)
            update(s,{},dict(speech_rate='82'))
            s=Store(folder)
            self.assertEqual(percent(s.config,'guest'),82)
            update(s,{},dict(intonation='Douce'))
            self.assertEqual(percent(s.config,'guest'),101)
            update(s,{},dict(intonation='Expressive'))
            self.assertEqual(percent(s.config,'guest'),82)
            update(s,{},dict(speech_rate='109'))
            self.assertEqual(percent(s.config,'guest'),109)
            for value in ('69','141','nan',None):
                with self.assertRaises(ValueError):update(s,{},dict(speech_rate=value))

    @unittest.skipUnless(library(),'libsonic0')
    def test_stream(self):
        with tempfile.TemporaryDirectory() as folder:
            s=Store(folder)
            pcm=array('h',(int(8000*math.sin(math.tau*220*i/24000)) for i in range(72000))).tobytes()
            for speed in (70,100,109,140):
                update(s,{},dict(speech_rate=str(speed)))
                t=Tempo(s.config,'guest')
                out=b''.join(t.feed(pcm[i:i+1920]) for i in range(0,len(pcm),1920))+t.feed(final=True)
                self.assertAlmostEqual(len(out)/len(pcm),100/speed,delta=.035)
                samples=array('h',out)
                hz=sum(a<0<=b for a,b in zip(samples,samples[1:]))*24000/len(samples)
                self.assertAlmostEqual(hz,220,delta=4)
                if speed==100:self.assertEqual(out,pcm)

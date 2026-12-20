import unittest
from unittest.mock import patch
from manu.audio import jack_clip, jack_silence, jack_lead
from manu.barge import Interruption


class JackTests(unittest.TestCase):
    def test_preserve_edges(self):
        for rate in (16000,24000):
            pcm=b'\x11\x03'*rate
            silence=jack_silence(rate)
            self.assertEqual(len(silence),2*int(.24*rate))
            lead=jack_lead(rate)
            self.assertTrue(lead.startswith(silence))
            self.assertFalse(any(lead))
            self.assertEqual(len(lead),round(rate*.9075)*2)
            self.assertEqual(jack_clip(pcm,rate),lead+pcm+silence)
            self.assertFalse(any(jack_lead(rate,0)))

    def test_loud_return_and_new_speech(self):
        with patch('manu.barge.ct.CDLL',side_effect=OSError):
            b=Interruption()
        class Echo:
            def speex_echo_cancellation(self,handle,mic,ref,out):out.raw=mic
            def WebRtcVad_Process(self,*args):return 1
        b.lib=b.web=Echo()
        b.echo=b.vad=True
        b.push((500).to_bytes(2,'little')*24000*3)
        for i in range(20):
            self.assertFalse(b.check((2700).to_bytes(2,'little')*1600,True))
        for i in range(4):
            cut=b.check((6200).to_bytes(2,'little')*1600,True)
        self.assertTrue(cut)

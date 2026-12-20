"""Playback reference, acoustic echo suppression and near-end voice detection."""
import ctypes as ct
from array import array
from collections import deque


def rms(data):
    a=array('h',data)[::4]
    return (sum(x*x for x in a)/max(1,len(a)))**.5


class Interruption:
    # Echo cancellation needs only the pending ALSA/pipe audio. Keep at most
    # five seconds even if a null sink or a stalled mic outruns real time.
    MAX_REFERENCE=5*16000*2

    def __init__(self):
        self.reference=bytearray()
        self.recent=deque(maxlen=6)
        self.levels=deque(maxlen=5)
        self.count=self.played=0
        self.echo=self.vad=None
        self.floor=55.
        try:
            self.lib=ct.CDLL('libspeexdsp.so.1')
            self.web=ct.CDLL('libwebrtc-audio-processing-1.so.3')
            ptr=ct.c_void_p
            self.lib.speex_echo_state_init.restype=ptr
            self.web.WebRtcVad_Create.restype=ptr
            self.web.WebRtcVad_Process.argtypes=[ptr,ct.c_int,ptr,ct.c_size_t]
            self.lib.speex_echo_cancellation.argtypes=[ptr,ptr,ptr,ptr]
            self.echo=ptr(self.lib.speex_echo_state_init(320,5120))
            self.vad=ptr(self.web.WebRtcVad_Create())
            if self.echo and self.vad:
                self.lib.speex_echo_ctl(self.echo,24,ct.byref(ct.c_int(16000)))
                self.web.WebRtcVad_Init(self.vad)
                self.web.WebRtcVad_set_mode(self.vad,2)
        except (OSError,AttributeError):
            self.close()

    def close(self):
        if self.echo:self.lib.speex_echo_state_destroy(self.echo)
        if self.vad:self.web.WebRtcVad_Free(self.vad)
        self.echo=self.vad=None

    def push(self,pcm):
        # 24 kHz mono S16 -> 16 kHz, used only as echo reference.
        n=len(pcm)//6
        buf=bytearray(4*n)
        for i in range(4):buf[i::4]=pcm[i:6*n:6]
        self.reference.extend(buf)
        if len(self.reference)>self.MAX_REFERENCE:
            del self.reference[:-self.MAX_REFERENCE]

    def clear(self):
        self.reference.clear()
        self.recent.clear()
        self.levels.clear()
        self.count=self.played=0

    def check(self,pcm,playing):
        if playing and not (self.echo and self.vad):
            return False
        reference=bytes(self.reference[:3200]).ljust(3200,b'\0')
        del self.reference[:3200]
        speech=0
        out=bytearray()
        for start in range(0,3200,640):
            block=pcm[start:start+640]
            if playing:
                clean=ct.create_string_buffer(640)
                self.lib.speex_echo_cancellation(self.echo,block,reference[start:start+640],clean)
                block=clean.raw
            out.extend(block)
            if self.vad and self.web.WebRtcVad_Process(self.vad,16000,block,320)==1:
                speech+=1
        self.recent.append(bytes(out))
        power=rms(out)
        if playing:
            if not self.played:self.count=0
            self.played+=1
        threshold=max(115,self.floor*2.7)
        if playing:
            self.levels.append(rms(reference))
            # At full USB gain the jack alone measured over 5x the
            # digital reference. Include delayed reflections and ALSA buffering.
            threshold=max(threshold,850,max(self.levels)*8)
        voiced=power>threshold and (speech>=3 or not self.vad)
        if not voiced and not playing:
            self.floor+=.1*(min(power,300)-self.floor)
        self.count=self.count+1 if voiced else 0
        return self.count>=(4 if playing else 2) and (not playing or self.played>=10)

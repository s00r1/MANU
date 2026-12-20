"""One 24 kHz mono PCM stream per utterance, with bounded read-ahead."""
import asyncio
import contextlib
import time

from .audio import jack_lead, jack_silence, gain
from .tempo import Tempo


class Playback:
    # Keep the websocket responsive when Gemini speaks faster than real time.
    # At most 4.32 MB of queued PCM on the NanoPi, regardless of turn length.
    BLOCK = 4800
    CAPACITY = 900

    def __init__(self, config, state, profile, *, volume=None, barge=None, language=None):
        self.config = config
        self.state = state
        self.volume = volume
        self.barge = barge
        self.envelope = state.get('voice_envelope')
        self.tempo = Tempo(config, profile, language=language)
        self.queue = asyncio.Queue(self.CAPACITY)
        self.process = self.task = None
        self.progress = time.monotonic()

    async def start(self):
        self.process = await asyncio.create_subprocess_exec(
            'aplay', '-q', '-D', self.config['speaker'], '-t', 'raw', '-f', 'S16_LE',
            '-c', '1', '-r', '24000', '--buffer-time=240000', '--period-time=20000',
            stdin=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
        self.state['speech_player'] = self.process
        self.state['face'] = 'talk'
        if self.envelope:
            self.envelope.clear()
        self.task = asyncio.create_task(self._play())

    async def _put(self, block):
        if self.task.done():
            self.task.result()  # Propagate an ALSA failure before queuing more.
        if self.queue.full():
            async with asyncio.timeout(12):
                await self.queue.put(block)
        else:
            self.queue.put_nowait(block)

    async def feed(self, raw):
        for i in range(0, len(raw), self.BLOCK):
            await self._put(raw[i:i+self.BLOCK])

    async def _write(self, pcm):
        if not pcm:
            return
        if self.barge:
            self.barge.push(pcm)
        if self.envelope:
            self.envelope.push(pcm)
        self.process.stdin.write(pcm)
        # A stuck pipe times out. A progressing, multi-minute turn never does.
        async with asyncio.timeout(10):
            await self.process.stdin.drain()
        self.progress = time.monotonic()

    async def _play(self):
        await self._write(jack_lead(24000))
        while (block := await self.queue.get()) is not None:
            level = self.config.get('volume', 70) if self.volume is None else self.volume
            await self._write(self.tempo.feed(gain(block, level)))
        await self._write(self.tempo.feed(final=True) + jack_silence(24000))
        self.process.stdin.close()
        # Only the OS/ALSA buffers are still pending at this point.
        async with asyncio.timeout(15):
            code = await self.process.wait()
        if code:
            raise OSError('Fin de lecture ALSA anormale')

    async def finish(self):
        try:
            await self._put(None)
            await self.task
        finally:
            await self.close()

    async def close(self):
        """Stop immediately on K3, a real interruption or session cancellation."""
        if self.task:
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
            self.task = None
        self.tempo.close()
        if self.process is not None:
            if self.process.returncode is None:
                with contextlib.suppress(ProcessLookupError):
                    self.process.kill()
                await self.process.wait()
            if self.state.get('speech_player') is self.process:
                self.state.pop('speech_player', None)
            self.process = None
            if self.envelope:
                self.envelope.clear()

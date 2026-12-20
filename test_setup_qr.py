import asyncio
import importlib.util
from manu.face import Face
import tempfile
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from manu.core import Store
from manu.hardware import render_eyes, setup_qr, qr_matrix
from manu.main import App


@unittest.skipUnless(importlib.util.find_spec("qrcode"),"qrcode")
class SetupDisplayTests(unittest.IsolatedAsyncioTestCase):
    async def test_pixel_and_portal(self):
        from manu.main import watch_setup
        with patch('manu.hardware.qr_matrix',side_effect=lambda value:value):
            self.assertEqual(setup_qr(),'WIFI:S:MANU-SETUP;T:nopass;P:;H:false;;')
        wifi=setup_qr()
        state={'wifi_qr':wifi}
        with patch('manu.main.has_station',side_effect=[True,False]):
            loop=asyncio.get_running_loop()
            done=asyncio.Event()
            seen=[]
            async def tick(*args):
                seen.append(state['wifi_qr'])
                if len(seen)==3:
                    done.set()
                    await asyncio.Future()
            with patch('manu.main.asyncio.sleep',tick):
                task=loop.create_task(watch_setup(state,'wlan0',wifi))
                try:await asyncio.wait_for(done.wait(),3)
                finally:
                    task.cancel()
                    await asyncio.gather(task,return_exceptions=True)
            self.assertEqual(seen,[wifi,qr_matrix('http://192.168.77.1/'),wifi])

    @patch("manu.main.radio_ready",return_value=True)
    @patch("manu.main.portal_ready",return_value=True)
    async def test_switch_display_with_network(self,portal,radio):
        with tempfile.TemporaryDirectory() as d:
            store=Store(d)
            app=App(store)
            reconnecting=asyncio.Event()
            allow_wifi=asyncio.Event()
            async def slow_wifi(iface,config):
                reconnecting.set()
                await allow_wifi.wait()
                return True
            proc=MagicMock(returncode=None)
            proc.wait=AsyncMock()
            with patch('manu.main.command',AsyncMock(return_value=True)), \
                 patch('manu.main.asyncio.sleep',AsyncMock()), \
                 patch('manu.main.asyncio.create_subprocess_exec',AsyncMock(return_value=proc)), \
                 patch('manu.main.create_portal'),patch('manu.main.join_wifi',slow_wifi), \
                 patch('manu.main.Live.run',AsyncMock()):
                await app.action(1)
                self.assertEqual(len(app.state['wifi_qr']),29)
                pen=MagicMock()
                render_eyes(pen,None,app.state,{},1,'setup')
                self.assertGreater(pen.rectangle.call_count,100)
                pen.rounded_rectangle.assert_not_called()
                k2=asyncio.create_task(app.action(2))
                await asyncio.wait_for(reconnecting.wait(),3)
                try:
                    self.assertFalse(k2.done())
                    self.assertNotIn('wifi_qr',app.state)
                    eyes=MagicMock()
                    render_eyes(eyes,Face(),app.state,{},2.,app.state['face'])
                    self.assertEqual(eyes.rounded_rectangle.call_count,2)
                finally:
                    allow_wifi.set()
                    await k2
                self.assertTrue(app.state['manual_wake'])
                self.assertNotIn('wifi_qr',app.state)
                await app.stop()

    async def test_failed_setup_keeps_eyes(self):
        with tempfile.TemporaryDirectory() as d:
            app=App(Store(d))
            with patch('manu.main.command',AsyncMock(return_value=True)), \
                 patch('manu.main.asyncio.sleep',AsyncMock()), \
                 patch('manu.main.asyncio.create_subprocess_exec',AsyncMock(return_value=MagicMock(returncode=1))):
                await app.action(1)
                self.assertNotIn('wifi_qr',app.state)

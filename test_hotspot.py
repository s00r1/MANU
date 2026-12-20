"""K1 must advertise a usable network, and a stale supervisor cannot override K2."""
import asyncio
import socket
import tempfile
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from manu.core import Store
from manu.main import App, watch_setup
from manu.hotspot import radio_ready, portal_ready


class RadioTests(unittest.TestCase):
    @patch('manu.hotspot.shutil.which',return_value='/usr/sbin/hostapd_cli')
    @patch('manu.hotspot.subprocess.check_output')
    def test_radio_must_be_enabled_on_the_requested_channel(self,run,which):
        info=b'Interface wlan0\n\tssid MANU-SETUP\n\ttype AP\n\tchannel 6 (2437 MHz)\n'
        run.side_effect=[info,b'state=DISABLED\n',info,b'state=ENABLED\n',
                         info,info.replace(b'MANU-SETUP',b'Other'),info.replace(b'AP',b'managed')]
        self.assertFalse(radio_ready('wlan0',6))
        self.assertTrue(radio_ready('wlan0',6))
        self.assertFalse(radio_ready('wlan0',1))
        self.assertFalse(radio_ready('wlan0',6))
        self.assertFalse(radio_ready('wlan0',6))

    @patch('manu.hotspot.http.client.HTTPConnection')
    @patch('manu.hotspot.socket.socket')
    def test_dns_and_http_must_both_point_to_local_portal(self,sock,conn):
        dns=sock.return_value.__enter__.return_value
        dns.recv.return_value=b'MA'+socket.inet_aton('192.168.77.1')
        response=conn.return_value.getresponse.return_value
        response.status=302
        response.getheader.return_value='http://192.168.77.1/'
        self.assertTrue(portal_ready())
        response.status=503
        self.assertFalse(portal_ready())
        response.status=302
        dns.recv.side_effect=TimeoutError()
        self.assertFalse(portal_ready())


class SetupTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.app=App(Store(folder.name))

    async def test_no_qr_during_failure_and_only_one_restart(self):
        app=MagicMock()
        app.action=AsyncMock()
        app.setup_healthy=AsyncMock(return_value=False)
        state={'wifi_qr':'old'}
        with patch('manu.main.asyncio.sleep',AsyncMock()),patch('manu.main.qr_matrix'):
            await watch_setup(state,'wlan0','wifi',app)
        await asyncio.sleep(0)
        self.assertNotIn('wifi_qr',state)
        app.action.assert_awaited_once_with(1,setup_owner=asyncio.current_task())

    async def test_late_recovery_cannot_reopen_after_k2(self):
        self.app.start_setup=AsyncMock()
        await self.app.action(1,setup_owner=object())
        self.app.start_setup.assert_not_awaited()

    async def test_unavailable_radio_retries_another_channel(self):
        self.app.start_setup=AsyncMock(side_effect=[RuntimeError('radio inactive'),None])
        await self.app.action(1)
        self.assertEqual([call.args[-1] for call in self.app.start_setup.await_args_list],[6,1])
        self.assertNotIn('wifi_qr',self.app.state)

    async def test_station_retries_saved_profile_after_empty_scan(self):
        from manu.main import join_wifi
        with patch("manu.main.command",AsyncMock(return_value=False)) as command, \
             patch("manu.main.connected",AsyncMock(side_effect=[False,False,True])):
            self.assertTrue(await join_wifi("wlan0",dict(wifi_ssid="home",wifi_password="example")))
            self.assertIn("rescan",command.await_args_list[-2].args)
            self.assertIn("home",command.await_args_list[-1].args)

    async def test_unavailable_portal_does_not_show_qr(self):
        proc=MagicMock(returncode=None)
        proc.wait=AsyncMock()
        with patch('manu.main.command',AsyncMock(return_value=True)), \
             patch('manu.main.asyncio.sleep',AsyncMock()), \
             patch('manu.main.asyncio.create_subprocess_exec',AsyncMock(return_value=proc)), \
             patch('manu.main.radio_ready',return_value=True), \
             patch('manu.main.portal_ready',return_value=False), \
             patch('manu.main.create_portal'),patch('manu.main.setup_qr') as qr:
            await self.app.action(1)
            qr.assert_not_called()
            self.assertIsNone(self.app.server)
            self.assertIsNone(self.app.iface)
            self.assertNotIn('wifi_qr',self.app.state)

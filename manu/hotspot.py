"""Local readiness probes for the K1 access point. No Internet dependency."""
import http.client
import shutil
import socket
import subprocess


ADDRESS = '192.168.77.1'
SSID = 'MANU-SETUP'


def radio_ready(iface, channel):
    """Check both the kernel mode and hostapd when its CLI is installed."""
    try:
        info = subprocess.check_output(
            ['iw', 'dev', iface, 'info'], stderr=subprocess.DEVNULL, timeout=1.5)
        lines = [line.strip() for line in info.decode(errors='replace').splitlines()]
        if not ('type AP' in lines and f'ssid {SSID}' in lines and
                any(line.startswith(f'channel {channel} ') for line in lines)):
            return False
        if shutil.which('hostapd_cli'):
            status = subprocess.check_output(
                ['hostapd_cli', '-p', '/run/hostapd', '-i', iface, 'status'],
                stderr=subprocess.DEVNULL, timeout=1.5)
            if b'state=ENABLED' not in status.splitlines():
                return False
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def portal_ready():
    """Probe the actual captive DNS and HTTP listeners, not the public web."""
    conn = http.client.HTTPConnection(ADDRESS, timeout=1)
    try:
        # A query for setup.invalid. dnsmasq must answer with the portal address.
        query = bytes.fromhex('4d4101000001000000000000') + b'\x05setup\x07invalid\0\0\x01\0\x01'
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as dns:
            dns.settimeout(1)
            dns.connect((ADDRESS, 53))
            dns.send(query)
            reply = dns.recv(512)
            if reply[:2] != query[:2] or not reply.endswith(socket.inet_aton(ADDRESS)):
                return False
        conn.request('HEAD', '/generate_204')
        response = conn.getresponse()
        return response.status == 302 and response.getheader('Location') == f'http://{ADDRESS}/'
    except (OSError, http.client.HTTPException):
        return False
    finally:
        conn.close()

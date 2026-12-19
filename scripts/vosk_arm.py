"""Remove the executable-stack request of the known Vosk 0.3.45 ARMv7 wheel."""
import hashlib
import os
from pathlib import Path
import struct
import sys
import tempfile

ARMV7_SHA256 = '50e9e705777774ce3f33636939c10cfa2c27d2d2c6441466146f35dacd4e9be4'


def harden(path):
    data = bytearray(path.read_bytes())
    if data[:6] != b'\x7fELF\x01\x01' or struct.unpack_from('<H', data, 18)[0] != 40:
        raise ValueError('Bibliothèque ARM 32 bits attendue')
    start = struct.unpack_from('<I', data, 28)[0]
    size, count = struct.unpack_from('<HH', data, 42)
    if size != 32 or start + count * size > len(data):
        raise ValueError('En-têtes ELF invalides')
    for offset in range(start, start + size * count, size):
        if struct.unpack_from('<I', data, offset)[0] != 0x6474e551:  # PT_GNU_STACK
            continue
        if not data[offset + 24] & 1:
            return
        if hashlib.sha256(data).hexdigest() != ARMV7_SHA256:
            raise ValueError('Version Vosk différente, aucune modification effectuée')
        data[offset + 24] &= 0xfe  # clear PF_X, keep read/write
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            new = Path(tmp) / path.name
            new.write_bytes(data)
            os.chmod(new, path.stat().st_mode & 0o777)
            new.replace(path)
        return
    raise ValueError('Segment GNU_STACK absent')


if __name__ == '__main__':
    harden(Path(sys.argv[1]))

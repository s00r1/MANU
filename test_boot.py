import tempfile
import unittest
from pathlib import Path
from scripts.bootcheck import check


class BootTests(unittest.TestCase):
    def test_repair(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            app=root/'manu'
            app.mkdir()
            version=app/'__init__.py'
            version.write_text('v=1')
            module=app/'world.py'
            module.write_text('FIELDS={}')
            check(root,True)
            module.write_bytes(b'')
            check(root)
            self.assertEqual(module.read_text(),'FIELDS={}')
            module.write_text('change=True')
            check(root)
            self.assertEqual(module.read_text(),'change=True')
            module.unlink()
            check(root)
            self.assertEqual(module.read_text(),'FIELDS={}')
            version.write_text('v=2')
            module.write_bytes(b'')
            check(root)
            self.assertEqual(module.read_bytes(),b'')

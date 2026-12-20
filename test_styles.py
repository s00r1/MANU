import tempfile
import unittest
from manu.core import Store
from manu.personality import effective
from manu.settings_api import update
from manu.styles import direction


class StyleTests(unittest.TestCase):
    def test_register_and_override(self):
        with tempfile.TemporaryDirectory() as d:
            store=Store(d)
            c=store.config
            c['personality']={'humour':42}
            update(store,{},dict(register='Banlieue / verlan',intonation='Mordante',intensity='Très marqué'))
            c=store.config
            self.assertEqual(effective(c,'invité')['humour'],42)
            self.assertIn('vénère',direction(effective(c,'invité')))
            self.assertNotIn('accumulation de verlan',store.prompt('invité'))
            c['profiles']['Alice']={'personality':{'register':'Soutenu'}}
            self.assertNotIn('vénère',direction(effective(c,'Alice')))
            self.assertNotIn('banlieue parisienne',store.prompt('Alice'))
            with self.assertRaises(ValueError):
                update(store,{},dict(intensity='fortissimo'))

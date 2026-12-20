import unittest
from manu.languages import request, SPEED
from manu.radio import control
from manu.local import normalize
from manu.tempo import percent


class LanguageTests(unittest.TestCase):
    def test_request(self):
        for phrase, target in [
            ('Parle en arabe','Arabe'),('Parle-moi en darija','Arabe marocain (darija)'),
            ('Peux-tu répondre en japonais ?','Japonais'),('Reviens au français','Français'),
            ('Passe en arabe algérien','Arabe algérien'),('Réponds en anglais britannique','Anglais britannique'),
            ('Mets une radio en arabe',None),('Ne parle pas en russe',None),
            ('Traduis ce mot en italien',None),('Parle en franco-arabe',None)]:
            self.assertEqual(request(phrase),target,phrase)
        for language in SPEED:
            self.assertEqual(control(normalize('parle en '+language)),('language',language))

    def test_profile(self):
        c={'profiles':{'test':{'personality':{'language':'Français'}}}}
        self.assertEqual(percent(c,'test','Arabe'),107)
        self.assertEqual(percent(c,'test'),109)

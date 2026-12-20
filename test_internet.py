import unittest
from unittest.mock import patch,AsyncMock
from datetime import datetime,timezone,timedelta
from email.utils import format_datetime
from xml.etree import ElementTree as ET
from manu.internet import research
from manu import sources as src


class InternetTests(unittest.IsolatedAsyncioTestCase):
    async def test_privacy(self):
        for args,config in [
                ({'type':'web','sujet':'un exemple'},{'free_search':False}),
                ({'type':'web','sujet':'mot de passe secret'},{}),
                ({'type':'web','sujet':'contact@example.com'},{}),
                ({'type':'meteo'},{}),
                ({'type':'web','sujet':'https://example.com'},{}),
                ({'type':'unknown','sujet':'test'},{}),
                ({'type':'aliment','sujet':'texte libre'},{}),
        ]:
            with patch('manu.sources.fetch') as http:
                self.assertFalse((await research(args,config))['ok'])
                http.assert_not_called()

    async def test_foot(self):
        self.assertEqual(src.team_match("l'OM")[1],'176')
        self.assertEqual(src.team_match('foot du FC Nantes')[1],'165')
        self.assertIsNone(src.team_match('Rome'))
        with patch('manu.sources.football',return_value=[src.item('ESPN','Nantes')]) as lookup:
            data=await research({'type':'calendrier','sujet':'FC Nantes'}, {})
            self.assertTrue(data['ok'])
            self.assertEqual(lookup.call_args.args[2],'calendrier')

    async def test_no_invented_answer(self):
        with patch('manu.sources.fetch',side_effect=TimeoutError):
            for kind in ('web','actualites','meteo','calendrier'):
                answer=await research({'type':kind,'sujet':'Nantes'}, {})
                self.assertFalse(answer['ok'])
                self.assertNotIn('resultats',answer)

    async def test_fallback(self):
        with patch('manu.sources.web',side_effect=TimeoutError),patch('manu.sources.wiki',return_value=[src.item('Wikipédia','Nantes')]),patch('manu.sources.instant',return_value=[]),patch('manu.sources.wiby',return_value=[]):
            data=await research({'type':'web','sujet':'Nantes'}, {})
            self.assertEqual(data['resultats'][0]['source'],'Wikipédia')

    async def test_recent(self):
        xml=ET.Element('rss')
        now=datetime.now(timezone.utc)
        for day in [0,-12,2,-1]:
            row=ET.SubElement(xml,'item')
            ET.SubElement(row,'title').text='Nouvelle '+str(day)
            ET.SubElement(row,'pubDate').text=format_datetime(now+timedelta(days=day))
        with patch('manu.sources.fetch',return_value=xml):
            data=await research({'type':'actualites','sujet':''}, {})
            self.assertEqual([x['titre'] for x in data['resultats']],['Nouvelle 0','Nouvelle -1'])

    async def test_weather(self):
        with patch('manu.sources.weather',return_value=[src.item('Open-Meteo','Nantes')]) as w:
            await research({'type':'meteo','jours':45},{'weather_city':'Nantes'})
            w.assert_called_once_with('Nantes','','meteo',16)
        with patch('manu.sources.fetch',return_value={'results':[]}):
            self.assertFalse((await research({'type':'meteo','sujet':'sanslieu'},{}))['ok'])

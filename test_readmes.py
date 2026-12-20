"""Vérifie que les README traduits gardent la structure du guide de référence."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
LANGUAGES = "ar en de zh es it pt ko tr ru".split()


def structure(text):
    """Ordre des titres, dimensions des tableaux, listes et blocs de commandes."""
    return (
        [line.count("|") if line.startswith("|") else line
         for line in re.findall(r"^#+ |^\|.*\|$|^- |^\d+\. ", text, re.M)],
        re.findall(r"```.*?```", text, re.S),
    )


def links(text):
    return re.findall(r'(?:\]\(|(?:href|src)=")([^")]+)', text)


class ReadmeTests(unittest.TestCase):
    def test_translations(self):
        french = (ROOT / "README.md").read_text(encoding="utf-8")
        guide = next(link.rsplit("/", 1)[-1] for link in links(french)
                     if "MANU-Guide-FR-" in link)
        for lang in LANGUAGES:
            name = f"README.{lang}.md"
            with self.subTest(file=name):
                doc = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn(f"]({name})", french.splitlines()[0])
                self.assertEqual(doc.splitlines()[0], french.splitlines()[0])
                local = guide.replace("-FR-", f"-{lang.upper()}-")
                expected = french.replace(guide, local).replace(
                    "docs/MODE%20D%27EMPLOIS.pdf", f"docs/guides/{local}")
                self.assertEqual(links(doc), links(expected))
                self.assertEqual(structure(doc), structure(french))
                self.assertRegex(doc, r"!\[[^\]]+\]\(docs/manu\.svg\)")
                for link in links(doc):
                    if link.startswith("#"):
                        self.assertIn(f'id="{link[1:]}"', doc)
                    elif "://" not in link:
                        self.assertTrue((ROOT / unquote(link)).is_file(), link)

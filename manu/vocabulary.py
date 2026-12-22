"""Translate user commands into complete phrases understood by the local Vosk model."""
import json
import re
import unicodedata
from functools import lru_cache


def words(text):
    return ' '.join(re.findall(r'[^\W_]+', unicodedata.normalize('NFC', text.casefold())))


def plain(text):
    return ''.join(c for c in unicodedata.normalize('NFD', words(text))
                   if not unicodedata.combining(c))


def pronunciation(model, word):
    """Prefer a real dictionary entry. Try French syllables for uncommon names."""
    lookup = getattr(model, 'vosk_model_find_word', None)
    if not callable(lookup):
        return word

    @lru_cache(None)
    def known(part):
        found = lookup(part)
        return not isinstance(found, int) or found >= 0

    if known(word):
        return word
    if plain(word) != word and known(plain(word)):
        return plain(word)
    if not 4 <= len(word) <= 24 or not re.fullmatch('[a-zà-öø-ÿ]+', word):
        return None

    @lru_cache(None)
    def split(start, left):
        if start == len(word):
            return ()
        if not left:
            return None
        # Avoid isolated letters (pronounced as their alphabet names).
        for end in range(min(start+8, len(word)), start+1, -1):
            part = word[start:end]
            if not re.search('[aàâeéèêëiîïoôöuùûüy]', part) or not known(part):
                continue
            tail = split(end, left-1)
            if tail is not None:
                return (part, *tail)
        return None

    for size in (2, 3, 4):
        parts = split(0, size)
        if parts:
            return ' '.join(parts)
    return None


def spoken(model, phrase):
    parts = [pronunciation(model, w) for w in words(phrase).split()]
    return ' '.join(parts) if parts and all(parts) else None


class Decoder:
    """Canonicalize split names in recognition results, retaining speaker metadata."""
    def __init__(self, engine, substitutions):
        self.engine = engine
        self.substitutions = sorted(substitutions.items(), key=lambda pair: -len(pair[0]))

    def __getattr__(self, attr):
        return getattr(self.engine, attr)

    def convert(self, raw, field):
        result = json.loads(raw)
        text = result.get(field, '')
        for phrase, target in self.substitutions:
            replaced = re.sub(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', lambda _: target, text)
            if replaced != text:
                result[field] = replaced
                return json.dumps(result, ensure_ascii=False)
        return raw

    def Result(self):
        return self.convert(self.engine.Result(), 'text')

    def PartialResult(self):
        return self.convert(self.engine.PartialResult(), 'partial')

    def FinalResult(self):
        return self.convert(self.engine.FinalResult(), 'text')


def decoder(speech, commands, extras=()):
    grammar = ['[unk]', *extras]
    substitutions = {}
    for command in commands:
        phrase = spoken(speech.model, command)
        # Vosk silently discards unknown words. Never turn "stop <name>" into "stop".
        if phrase:
            grammar.append(phrase)
            if phrase != words(command):
                substitutions[phrase] = words(command)
    args = json.dumps(list(dict.fromkeys(grammar)), ensure_ascii=False)
    engine = speech.cls(speech.model, 16000, args)
    return Decoder(engine, substitutions) if substitutions else engine

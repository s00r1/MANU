"""Find a single public YouTube song. Keep yt-dlp out of the voice process."""
import asyncio
from difflib import SequenceMatcher
import json
import re
import sys
import unicodedata
from urllib.parse import urlsplit

from .vocabulary import plain

SITE = r"(?:you\s*t(?:u|ou)be?|youtoub)(?:\s+music)?"
REQUEST = re.compile(
    r"^(?:(?:est ce que )?(?:tu peux|peux tu|pourrais tu|tu pourrais|je veux|je voudrais|j aimerais) )?"
    r"(?:(?:me )?(?:faire|fais|fait) (?:moi |me )?(?:ecouter|entendre)|"
    r"(?:me )?(?:mets|met|mes|mais|mettre|lance|lancer|joue|jouer|ecouter|entendre|passe|passer|diffuse)"
    r"(?: moi)?|(?:cherche|recherche|trouve)(?: moi)? et (?:joue|lance))\b"
)
SCHEDULE = re.compile(r'\b(?:demain|apres demain|ce soir|plus tard|reveil|alarme|minuteur|rappelle moi|'
                      r'dans (?:\w+ ){1,3}(?:secondes?|minutes?|heures?)|a \w+ heures?)\b')
ID = re.compile(r'[A-Za-z0-9_-]{11}')
MISSING = 'Quel titre veux-tu écouter sur YouTube ? Donne-moi aussi le nom de l’artiste.'
NO_MATCH = 'Je n’ai pas trouvé ce morceau sur YouTube. Tu peux préciser le titre et l’artiste ?'
UNAVAILABLE = 'Je n’arrive pas à lire ce morceau sur YouTube. Tu veux essayer une autre version ?'
TIMEOUT = 'YouTube met trop de temps à répondre. Tu veux réessayer ?'


def request(text):
    """None means another intent. An empty string means the song is missing."""
    s = plain(text)
    if not re.search(r'\b'+SITE+r'\b', s) or SCHEDULE.search(s):
        return None
    s = re.sub(r'^(?:s il te plait |sur '+SITE+r' )', '', s)
    # Common substitutions from the French on-device decoder for 'mets-moi'.
    s = re.sub(r'^memoire (?=sur '+SITE+r' (?:la chanson|le morceau|le titre|la musique) )', 'mets moi ', s)
    s = re.sub(r'^moi ecouter ', 'fais moi ecouter ', s)
    m = REQUEST.match(s)
    if not m:
        return None
    s = re.sub(r'\b(?:(?:sur|depuis|avec) )?'+SITE+r'\b', ' ', s[m.end():])
    s = ' '.join(s.split())
    s = re.sub(r'^(?:du|de l) ', '', s)
    s = re.sub(r' (?:s il te plait|merci)$', '', s)
    s = re.sub(r'^(?:(?:le|la|une?|du|de la) )?(?:chanson|musique|titre|morceau|son|clip|video)'
               r'(?: (?:intitulee?|qui s appelle|de|du))?(?: |$)', '', s)
    return unicodedata.normalize('NFC',s.strip())


def query(value):
    """A search term is never interpreted as an URL, path, playlist or option."""
    if not isinstance(value, str) or len(value) > 180 or '://' in value or '@' in value:
        return ''
    value = ' '.join(value.split())
    if not plain(value) or value.startswith(('-', '/', '\\')):
        return ''
    return value


def coverage(needed, words):
    # A decoder sometimes hears a title as several shorter words. Compare
    # contiguous groups against one title word, without matching on artist alone.
    matched=set()
    joined=''.join(words)
    for i,w in enumerate(needed):
        if w in words or len(w)>=4 and w in joined:
            matched.add(i)
            continue
        for start in range(max(0,i-2),i+1):
            for end in range(i+1,min(len(needed),start+3)+1):
                group=''.join(needed[start:end])
                if len(group)<5:continue
                threshold=.77 if end-start>1 and len(group)>=8 else .84
                if any(abs(len(group)-len(x))<=2 and group[0]==x[0] and
                       SequenceMatcher(None,group,x).ratio()>=threshold for x in words):
                    matched.update(range(start,end))
                    break
    return len(matched)/max(1,len(needed))


def ranked(entries, term):
    """Consider the title and artist together. Prefer the original unless asked otherwise."""
    def keywords(text):
        return [w for w in text.split() if w not in ('de','par','du','d','la','le','les','des')]
    text=plain(term)
    needed=keywords(text) or text.split()
    parts=re.split(r' (?:de|par|d) ',text,maxsplit=1)
    variants = {'karaoke', 'cover', 'remix', 'instrumental', 'live', 'reprise', 'slowed', 'reaction', 'tuto'}
    candidates = []
    for pos, entry in enumerate(entries):
        if not isinstance(entry,dict) or not ID.fullmatch(str(entry.get('id') or '')):
            continue
        if entry.get('is_live') or entry.get('live_status') in ('is_live', 'is_upcoming', 'post_live'):
            continue
        if entry.get('availability') in ('private','premium_only','subscriber_only','needs_auth'):
            continue
        title = entry.get('title') or ''
        if not title:
            continue
        words = plain(title+' '+(entry.get('channel') or entry.get('uploader') or '')).split()
        match=coverage(needed, words)
        if match<.6:continue
        if len(parts)==2 and any(coverage(keywords(p),words)<.5 for p in parts if keywords(p)):
            continue
        found = variants.intersection(words)
        if not variants.intersection(needed).issubset(found):
            continue
        score = (match - .30*len(found.difference(needed)) - .038*pos
                 + .09*bool({'official','officiel','topic'}.intersection(words)))
        candidates.append((score,entry['id']))
    return [video for _,video in sorted(candidates, reverse=True)]


def stream_url(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 12000:
        return False
    try:
        u = urlsplit(value)
        return bool(u.scheme == 'https' and u.hostname and u.hostname.endswith('.googlevideo.com')
                    and u.username is None and u.port in (None,443) and u.path == '/videoplayback'
                    and '\\' not in value and not any(ord(ch)<33 for ch in value))
    except ValueError:
        return False


def extract(term):
    """Worker only. Search cheaply, then resolve at most two relevant results."""
    from yt_dlp import YoutubeDL
    from yt_dlp.utils import DownloadError
    options = dict(quiet=True, no_warnings=True, cachedir=False, noplaylist=True,
                   socket_timeout=6, retries=1, extractor_retries=1,
                   extract_flat='in_playlist', js_runtimes={},
                   format='bestaudio[protocol=https]/best[protocol=https][height<=360]')
    with YoutubeDL(options) as ydl:
        page = ydl.extract_info('ytsearch6:'+term, download=False)
        picks = ranked(page.get('entries') or [], term)
        if not picks:
            return {'error': NO_MATCH}
        for video in picks[:2]:
            try:
                info = ydl.extract_info('https://www.youtube.com/watch?v='+video, download=False)
            except DownloadError:
                continue
            if (info and info.get('id') == video and not info.get('is_live')
                    and info.get('acodec') != 'none' and stream_url(info.get('url'))):
                return {'title': str(info['title'])[:200], 'url': info['url']}
    return {'error': UNAVAILABLE}


async def resolve(term, timeout=25):
    """Bound CPU use and make K3 cancellation release the worker immediately."""
    term = query(term)
    if not term:
        return {'error': MISSING}
    proc = None
    try:
        proc = await asyncio.create_subprocess_exec(
            sys.executable, '-m', 'manu.youtube', stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
        output, _ = await asyncio.wait_for(proc.communicate(term.encode('utf-8')), timeout)
        if proc.returncode == 0:
            data = json.loads(output)
            if isinstance(data, dict):
                if data.get('error') == NO_MATCH:
                    return {'error': NO_MATCH}
                if stream_url(data.get('url')) and isinstance(data.get('title'), str):
                    return data
    except asyncio.TimeoutError:
        return {'error': TIMEOUT}
    except (OSError, ValueError):
        pass
    finally:
        if proc and proc.returncode is None:
            try:proc.kill()
            except ProcessLookupError:pass
            await proc.wait()
    return {'error': UNAVAILABLE}


if __name__ == '__main__':
    try:
        term = query(sys.stdin.buffer.read(1024).decode('utf-8'))
        result = extract(term) if term else {'error': MISSING}
    except Exception:
        result = {'error': UNAVAILABLE}
    print(json.dumps(result))

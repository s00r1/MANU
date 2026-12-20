"""Language names used by settings and French voice commands, not a provider guarantee."""
import re
import unicodedata

SPEED = {
    'Français':0,'Anglais':2,'Arabe':-2,'Espagnol':4,'Italien':3,'Allemand':-3,
    'Arabe marocain (darija)':-1,'Arabe algérien':-1,'Arabe tunisien':-1,
    'Arabe égyptien':-2,'Arabe libanais':-2,'Arabe standard moderne':-3,
    'Anglais britannique':0,'Anglais américain':3,'Français québécois':-1,
    'Espagnol du Mexique':2,'Portugais':2,'Portugais du Brésil':1,
    'Néerlandais':0,'Russe':-2,'Polonais':-2,'Ukrainien':-2,'Turc':1,
    'Grec':1,'Roumain':1,'Suédois':0,'Danois':0,'Norvégien':0,'Finnois':-2,
    'Tchèque':-2,'Hongrois':-2,'Hébreu':0,'Persan':-1,'Hindi':1,'Bengali':0,
    'Ourdou':0,'Tamoul':1,'Chinois mandarin':-4,'Cantonais':-4,'Japonais':1,
    'Coréen':1,'Thaï':-2,'Vietnamien':-2,'Indonésien':1,'Malais':1,'Swahili':0,
    'Catalan':2,'Basque':0,'Breton':0,'Corse':1,'Créole haïtien':0,
}


def folded(name):
    value=unicodedata.normalize('NFKD',name.casefold())
    return ' '.join(re.findall('[a-z]+',''.join(c for c in value if not unicodedata.combining(c))))


NAMES={folded(k):k for k in SPEED}
NAMES.update({
    'arabe marocain':'Arabe marocain (darija)','marocain':'Arabe marocain (darija)',
    'darija':'Arabe marocain (darija)','darija marocaine':'Arabe marocain (darija)',
    'algerien':'Arabe algérien','darija algerienne':'Arabe algérien',
    'tunisien':'Arabe tunisien','egyptien':'Arabe égyptien','libanais':'Arabe libanais',
    'arabe litteraire':'Arabe standard moderne','arabe standard':'Arabe standard moderne',
    'quebecois':'Français québécois','francais du quebec':'Français québécois',
    'bresilien':'Portugais du Brésil','portugais bresilien':'Portugais du Brésil',
    'espagnol mexicain':'Espagnol du Mexique','chinois':'Chinois mandarin',
    'mandarin':'Chinois mandarin','americain':'Anglais américain','anglais des etats unis':'Anglais américain',
})


def request(text):
    s=folded(text)
    s=re.sub(r'^(?:(?:wesh )?manu |peux tu |tu peux |s il te plait |maintenant |je veux que tu )+','',s)
    s=re.sub(r' (?:s il te plait|merci|manu|maintenant)$','',s)
    m=re.fullmatch(r'(?:parle[rsz]?|repondre|reponds?|passe|repasse|reviens|continue|discute)(?: moi)? (?:en |au |le |la |l )?(?:dialecte )?(.+)',s)
    if m:return NAMES.get(m[1])


RULES = (
    "La langue du profil est uniquement la langue de départ. Une demande explicite de parler "
    "dans une langue ou un dialecte, même hors menu, prime sur le profil et le registre français. "
    "Réponds immédiatement dans la variété demandée, avec ses mots et sa grammaire, et garde-la "
    "aux tours suivants même si la question est en français, jusqu’à une nouvelle demande. "
    "Une traduction ponctuelle ne change pas la langue de conversation. Ne confonds pas langue, "
    "recherche de radio et style franco-arabe. Si tu ne maîtrises pas la variété, dis-le brièvement "
    "et propose une alternative sans imiter un accent de façon caricaturale."
)

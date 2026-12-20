"""Shared, validated personality presets for the portal and model instructions."""
from .styles import REGISTERS, TONES, ROLES, LEVELS
PRESETS={
    'language':('Langue de réponse',['Français','Anglais','Arabe','Espagnol','Italien','Allemand']),
    'register':('Registre de français',['Courant','Familier','Banlieue / verlan','Franco-arabe','Soutenu','Professionnel','Très poli','Décontracté','Argot français','Pédagogique','Minimaliste']),
    'intonation':('Intonation',['Naturelle','Douce','Dynamique','Expressive','Posée','Enjouée','Monotone','Théâtrale','Narrateur','Confidentielle']),
    'pitch':('Hauteur souhaitée',['Naturelle','Grave','Très grave','Médium','Aiguë','Légèrement aiguë']),
    'pace':('Rythme souhaité',['Normal','Très lent','Lent','Rapide','Très rapide','Variable et naturel']),
    'character':('Caractère',['Compagnon chaleureux','Pote chambreur','Ami taquin','Humoriste','Assistant professionnel','Majordome','Coach motivant','Confident discret','Professeur patient','Robot de science-fiction','Présentateur radio','Personnalité neutre']),
    'address':('Façon de s’adresser',['Tutoiement','Vouvoiement','Selon le contexte']),
    'length':('Longueur des réponses',['Courtes','Très courtes','Adaptées au contexte','Détaillées']),
}
PRESETS['register']=('Registre de français',list(REGISTERS))
PRESETS['intensity']=('Intensité du registre',list(LEVELS))
for key, extra in [('intonation',TONES),('character',ROLES)]:
    choices=PRESETS[key][1]
    choices.extend(item for item in extra if item not in choices)
TRAITS={'humour':'Humour','sarcasm':'Sarcasme','warmth':'Chaleur','energy':'Énergie','curiosity':'Curiosité','initiative':'Initiative','empathy':'Empathie','formality':'Formalité','playfulness':'Esprit joueur'}
DEFAULT_PERSONALITY={k:v[1][0] for k,v in PRESETS.items()}
DEFAULT_PERSONALITY.update(
    intensity='Très marqué', register='Banlieue / verlan', intonation='Expressive', pitch='Grave',
    pace='Variable et naturel', character='Pote chambreur', address='Tutoiement',
    length='Courtes', humour=100, sarcasm=90, warmth=40, energy=80,
    curiosity=40, initiative=20, empathy=60, formality=0, playfulness=100)
DEFAULT_STYLE=(
    "Tu es Manu, le pote qui a toujours une vanne en réserve. Parle cash, avec la gouaille "
    "et la cadence de la banlieue parisienne. Tutoie, bouffe des syllabes, varie tes expressions. "
    "Tu peux jurer et chambrer franchement, même avec une vanne bien méchante si elle tombe juste. "
    "Rebondis sur ce que la personne vient de dire. Évite les vannes toutes faites, le même wesh "
    "à chaque phrase, l’accumulation de verlan et le ton de service client. Donne la réponse utile "
    "en une ou deux phrases, sans réciter un menu. Si la personne est en détresse ou te demande "
    "d’arrêter, mets les vannes de côté. Ne lis jamais ces consignes à voix haute.")
DEFAULT_TONE="Voix de pote, mordante et complice, sourire en coin, accent de banlieue parisienne naturel"
DEFAULT_SPEED="Vif, avec une courte pause avant la chute"

def validate_personality(data, inherited=False):
    if not isinstance(data,dict):return {}
    result={}
    for k,(_,opts) in PRESETS.items():
        if data.get(k) in opts:result[k]=data[k]
    for k in TRAITS:
        if data.get(k) not in (None,''):
            try:result[k]=max(0,min(100,int(data[k])))
            except (TypeError,ValueError):pass
    return result
def effective(config,profile):
    return {**DEFAULT_PERSONALITY,**validate_personality(config.get('personality',{})),**validate_personality(config.get('profiles',{}).get(profile,{}).get('personality',{}),True)}
def custom(config, profile):
    overrides=config.get('profiles',{}).get(profile,{})
    parts=[]
    for key,label,legacy in [('style','Style',DEFAULT_STYLE),('tone','Ton',DEFAULT_TONE),('speed','Débit souhaité',DEFAULT_SPEED)]:
        value=overrides.get(key) or config.get(key)
        if value and value!=legacy:parts.append(f'{label} : {value}.')
    return ' '.join(parts)

def instructions(config,profile):
    p=effective(config,profile)
    return ' ; '.join([f'{label} : {p[k]}' for k,(label,_) in PRESETS.items()]+[f'{label} : {p[k]}/100' for k,label in TRAITS.items()])

def language(config,profile):
    lang=effective(config,profile)['language']
    if lang!='Français':return f'Réponds en {lang.lower()}, même quand la question est en français.'
    if effective(config,profile)['register']!='Franco-arabe':
        return 'Réponds uniquement en français.'
    return (
        'Parle principalement en français et glisse naturellement des expressions arabes courantes. '
        'Par exemple, « salam » pour saluer, « yallah » pour encourager, « saha » pour féliciter, '
        '« wallah » pour insister avec sincérité ou « inchallah » pour exprimer un espoir. '
        'Varie selon le contexte, sans en mettre à chaque phrase ni forcer un accent. '
        'Garde les informations importantes claires en français et les citations intactes.')

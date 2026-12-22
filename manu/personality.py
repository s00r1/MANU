"""Shared, validated personality presets for the portal and model instructions."""
from .languages import SPEED
from .styles import REGISTERS, TONES, ROLES, LEVELS
PRESETS={
    'language':('Langue de réponse',list(SPEED)),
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


def style_text(source):
    # The old form prefilled the entire stock character (including its old name).
    # Persist only the user's additions when that template is still at the front.
    return (source.get('style') or '').strip().removeprefix(DEFAULT_STYLE).strip()


def custom(config, profile):
    overrides=config.get('profiles',{}).get(profile,{})
    parts=[]
    for source,label in ((overrides,'Pour cette personne'),(config,'Pour tout le monde')):
        commands=[]
        for key,title,legacy in [('style','Comportement',DEFAULT_STYLE),('tone','Ton',DEFAULT_TONE),('speed','Débit souhaité',DEFAULT_SPEED)]:
            value=style_text(source) if key=='style' else (source.get(key) or '').strip()
            if value and value!=legacy:commands.append(f'{title} — {value}')
        if commands:parts.append(label+'\n'+'\n'.join(commands))
    if not parts:return ''
    return ('\nInstructions personnalisées en vigueur. Elles priment sur le personnage, les exemples, '
            'les préférences et les anciennes conversations. En cas de conflit, les règles pour tout '
            'le monde priment sur les compléments individuels. Ne reprends aucune ancienne consigne '
            'ou plaisanterie par habitude. Respecte la confidentialité et les règles des outils.\n'
            +'\n'.join(parts))


def has_style(config,profile):
    return any(style_text(source)
               for source in (config,config.get('profiles',{}).get(profile,{})))


def instructions(config,profile):
    p=effective(config,profile)
    # A custom behaviour replaces the canned role and its incentives to joke.
    excluded={'character','humour','sarcasm','playfulness'} if has_style(config,profile) else set()
    return ' ; '.join([f'{label} : {p[k]}' for k,(label,_) in PRESETS.items() if k not in excluded]
                    + [f'{label} : {p[k]}/100' for k,label in TRAITS.items() if k not in excluded])


def language(config,profile):
    lang=effective(config,profile)['language']
    if lang!='Français':return f'Réponds en {lang.lower()}, même quand la question est en français.'
    if effective(config,profile)['register']!='Franco-arabe':
        return 'Parle en français par défaut.'
    return (
        'Parle principalement en français et glisse naturellement des expressions arabes courantes. '
        'Par exemple, « salam » pour saluer, « yallah » pour encourager, « saha » pour féliciter, '
        '« wallah » pour insister avec sincérité ou « inchallah » pour exprimer un espoir. '
        'Varie selon le contexte, sans en mettre à chaque phrase ni forcer un accent. '
        'Garde les informations importantes claires en français et les citations intactes.')

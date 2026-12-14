"""Shared, validated personality presets for the portal and model instructions."""
PRESETS={
    'register':('Registre de français',['Courant','Familier','Banlieue / verlan','Soutenu','Professionnel','Très poli','Décontracté','Argot français','Pédagogique','Minimaliste']),
    'intonation':('Intonation',['Naturelle','Douce','Dynamique','Expressive','Posée','Enjouée','Monotone','Théâtrale','Narrateur','Confidentielle']),
    'pitch':('Hauteur souhaitée',['Naturelle','Grave','Très grave','Médium','Aiguë','Légèrement aiguë']),
    'pace':('Rythme souhaité',['Normal','Très lent','Lent','Rapide','Très rapide','Variable et naturel']),
    'character':('Caractère',['Compagnon chaleureux','Ami taquin','Humoriste','Assistant professionnel','Majordome','Coach motivant','Confident discret','Professeur patient','Robot de science-fiction','Présentateur radio','Personnalité neutre']),
    'address':('Façon de s’adresser',['Tutoiement','Vouvoiement','Selon le contexte']),
    'length':('Longueur des réponses',['Courtes','Très courtes','Adaptées au contexte','Détaillées']),
}
TRAITS={'humour':'Humour','sarcasm':'Sarcasme','warmth':'Chaleur','energy':'Énergie','curiosity':'Curiosité','initiative':'Initiative','empathy':'Empathie','formality':'Formalité','playfulness':'Esprit joueur'}
DEFAULT_PERSONALITY={k:v[1][0] for k,v in PRESETS.items()}
DEFAULT_PERSONALITY.update(dict(humour=60,sarcasm=20,warmth=75,energy=60,curiosity=50,initiative=35,empathy=75,formality=20,playfulness=60))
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
def instructions(config,profile):
    p=effective(config,profile)
    return ' ; '.join([f'{label} : {p[k]}' for k,(label,_) in PRESETS.items()]+[f'{label} : {p[k]}/100' for k,label in TRAITS.items()])

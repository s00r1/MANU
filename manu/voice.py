"""Small offline French voice bank. No network request or personal utterance."""
from pathlib import Path

phrases = {
    "puck1": "Vas-y, j’t’écoute.",
    "puck2": "Ouais, dis-moi.",
    "puck3": "Wesh, raconte !",
    "ready": "Oui, je t’écoute.",
    "manual": "Je suis là, parle-moi.",
    "offline": "Pour discuter, ajoute une clé Gemini dans mes réglages.",
    "lost": "Je n’arrive pas à me connecter. On réessaie dans un instant ?",
    "hello": "Bonjour ! Comment ça va ?",
    "name": "Bonjour ! Présente-toi en disant je m’appelle, puis ton prénom.",
    "repeat": "Quel est ton prénom ? Dis seulement ton prénom.",
    "ask": "Je n’ai pas bien entendu. Tu peux répéter ?",
    "saved": "C’est bon, ta voix est enregistrée.",
    "bye": "À bientôt !",
    "check": "Bonjour, voici ma nouvelle voix.",
    "yes": "D’accord !",
    "who": "Je m’appelle Manu.",
    "first": "Phrase un sur trois. Répète après moi. Ce matin je vais au marché pour acheter des fruits et des légumes.",
    "second": "Phrase deux sur trois. Répète après moi. Je parle tranquillement pour apprendre à reconnaître ma voix.",
    "third": "Phrase trois sur trois. Répète après moi. Demain après le déjeuner nous irons nous promener au bord de la mer."
}
BANK = Path(__file__).with_name('voice_fr')
INDEX = {line: name for name, line in phrases.items()}


def cached_audio(text):
    name = INDEX.get(text)
    if name:
        try:
            return (BANK / (name + '.wav')).read_bytes()
        except OSError:
            pass
    return None


def greeting(config, profile, state):
    from .personality import effective, has_style
    chosen=config.get('profiles',{}).get(profile,{}).get('voice') or config.get('voice')
    if has_style(config,profile) or chosen!='Puck' or effective(config,profile)['character']!='Pote chambreur':
        return phrases['ready']
    index=state.get('greeting_index',0)%3
    state['greeting_index']=index+1
    return phrases[('puck1','puck2','puck3')[index]]

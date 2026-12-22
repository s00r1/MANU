"""Les deux formulaires partagent les mêmes règles de renommage."""
import re
import unicodedata

from . import priority


def label(value):
    if not isinstance(value, str):
        raise ValueError("Saisis un nom et des phrases prononçables.")
    return " ".join(unicodedata.normalize("NFC", value).split())


def rename_phrase(phrase, old, new):
    # Keep an independent command intact. Never change 'manu' inside 'manuel'.
    if old.casefold() == new.casefold() or not old:
        return phrase
    return re.sub(r"(?<!\w)" + re.escape(old) + r"(?!\w)", lambda _: new,
                  phrase, flags=re.IGNORECASE)


def migrate(config, raw):
    """Repair legacy renames once, without rewriting explicit custom commands."""
    if raw.get('identity_version') == 1:
        return
    original = config.get("name")
    name = label(original) if isinstance(original, str) else ""
    if not priority.tokens(name):
        name = "Manu"
    config["name"] = name
    for key, default in (("wake_phrase", "wesh manu"), ("stop_phrase", priority.DEFAULT)):
        phrase = config.get(key)
        if not isinstance(phrase, str) or not priority.tokens(phrase):
            phrase = default
        if priority.tokens(phrase) in (("wesh manu", "salut manu", "bonjour manu", "manu")
                                      if key == "wake_phrase" else ("manu stop", "stop manu")):
            phrase = rename_phrase(phrase, "Manu", name)
        config[key] = label(phrase)
    config["identity_version"] = 1


def resolve(config, data, state):
    """An explicit command edited with the name always wins."""
    fields = ("name", "wake_phrase", "stop_phrase")
    if not any(k in data for k in fields):
        return {}
    old = config["name"]
    name = label(data.get("name", old))
    if not priority.tokens(name) or len(name) > 48:
        raise ValueError("Donne à ton assistant un nom prononçable de 48 caractères au maximum.")
    patch = {"name": name, "identity_version": 1}
    for key in ("wake_phrase", "stop_phrase"):
        previous = label(config[key])
        value = label(data.get(key, previous))
        if value == previous:
            value = rename_phrase(value, old, name)
        if not priority.tokens(value) or len(value) > 60:
            raise ValueError("Choisis des phrases prononçables de 60 caractères au maximum.")
        patch[key] = value
    if priority.tokens(old)!=priority.tokens(name):
        # The decoder can hear the previous name without mistaking it for the new one.
        patch['previous_name']=old
    if any(patch[k] != config[k] for k in fields):
        priority.validate(patch["stop_phrase"], patch["wake_phrase"], name,
                          state.get("speech_engine"))
    return patch


def confirmation(config):
    pending = config.get('enroll_profile')
    followup = ('Appuie sur K2 pour apprendre la voix de '+pending+'.' if pending
                else 'Appuie sur K2 pour appliquer les réglages.')
    return (f"Réveil « {config['wake_phrase']} » · Arrêt « {config['stop_phrase']} ». "
            + followup)

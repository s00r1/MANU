# ◕ ◕ MANU v0.7.0 | Conversation collective

**Une discussion, plusieurs personnes, une personnalité adaptée à chacune.**

Pré-release pour NanoPi NEO H3 (ARMv7). Le code et les simulations ont été testés sur GitHub Actions ; le banc matériel et les échanges Gemini réels restent à valider.

## Conversation collective

- Le sujet commun est conservé lors des changements d'interlocuteur et des reconnexions techniques.
- Les voix reconnues activent leur propre profil, leur voix Gemini et leurs réglages de caractère.
- Une nouvelle voix suffisamment distincte reçoit une proposition d'inscription rapide : prénom, accord, puis si nécessaire une phrase pour obtenir un deuxième échantillon cohérent.
- Le profil est sauvegardé localement et apparaît dans K1, sans inscription répétée lorsqu'il est reconnu de nouveau.
- Une voix ambiguë ou trop courte est traitée comme invitée. Le fil reste partagé sans deviner son identité.
- Les anciens souvenirs privés ne sont pas chargés dans les sessions collectives ; les paroles individuelles restent dans la mémoire de leur auteur, les réponses collectives restent dans le fil temporaire.
- Fil commun en RAM limité à 4–40 tours, effacé en veille ou K1/K3.

## Autres améliorations

Répertoire des personnes avec recherche par prénom, date de dernière détection et mode d'inscription. Délais maximum en cas d'interruption du flux vocal. Diagnostic du nombre de participants et des tours partagés. Réglages du mode groupe et de l'inscription rapide dans K1.

## Télécharger et installer

[Documentation complète](https://github.com/s00r1/MANU/blob/v0.7.0/README.md)

```bash
sudo apt update && sudo apt install -y git
git clone --branch v0.7.0 --depth 1 https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Armbian Debian 13 Minimal, NanoPi NEO première génération, Ethernet recommandé pour l'installation. Le ZIP contient les sources ; les dépendances et modèles sont téléchargés automatiquement. Pour vérifier le ZIP : `sha256sum -c SHA256SUMS.txt`.

## Limites de cette pré-release

L'identification biométrique est probabiliste et ne remplace pas l'authentification. Les voix simultanées et le bruit restent difficiles à distinguer. L'inscription rapide exige un consentement et des échantillons suffisamment cohérents ; sinon mode invité. La confidentialité ne peut pas empêcher qu'une réponse déjà prononcée à voix haute soit entendue par les autres. Le mode protégé est demi-duplex avec transcription locale et réponse audio Gemini. Le mode direct ne change pas automatiquement d'interlocuteur. Pas de garantie de latence ou d'annulation d'écho logicielle. La vérification matérielle GPIO, OLED, micro, sortie jack, hotspot, quotas et radio reste nécessaire.

## Validation

Compilation Python, syntaxe Bash, 62 tests logiciels incluant la continuité d'un sujet entre trois personnes, l'isolation du contexte privé et la réinscription évitée. La publication automatique ne s'exécute que si les tests et l'intégrité de l'archive sont validés.

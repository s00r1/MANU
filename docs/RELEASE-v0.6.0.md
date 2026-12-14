# MANU v0.6.0 • Multi-voix

> Pré-release de développement pour NanoPi NEO H3 (ARMv7). Le code et les simulations sont testés ; les validations sur appareil physique et avec une clé Gemini réelle restent nécessaires.

## Points forts

- Identification locale à chaque prise de parole : changement automatique de session, voix et mémoire entre interlocuteurs.
- Inconnus : inscription volontaire guidée ; voix ambiguës ou courtes : invité, sans reprendre les souvenirs d'un autre profil.
- Deux modes : protégé (transcription locale puis réponse Gemini vocale) ou direct (audio natif, sans changement de profil en cours).
- K1 : portail captif mobile, paramètres du son et du caractère, profils et mémoire ; K2 : ouverture manuelle ; K3 : arrêt immédiat du processus audio de conversation.
- Mesures de délai avant premier audio, gestion des erreurs réseau, délais bornés, traitement de la mémoire hors boucle audio, fréquence OLED réglable.
- Scénarios, radios, réveils récurrents, clés API multiples et diagnostic matériel.

## Installation

Armbian Debian 13 Minimal, NanoPi NEO première génération, Ethernet pour la première installation. Lire le [README](https://github.com/s00r1/MANU/blob/v0.6.0/README.md) et les limites matérielles avant de flasher.

```bash
sudo apt update && sudo apt install -y git
git clone --branch v0.6.0 --depth 1 https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Le ZIP contient les sources, l'installateur, les tests et la documentation ; les modèles et dépendances sont téléchargés lors de l'installation. Vérification facultative : `sha256sum -c SHA256SUMS.txt`.

## Limites

Pas de validation matérielle ARM sur banc, pas de mesure de latence physique, pas d'annulation d'écho logicielle intégrée. Le mode protégé attend la fin de la phrase et la fin de la réponse ; il ne sépare pas les voix simultanées. Les correspondances vocales ne sont pas une authentification. Les transcriptions de conversation sont envoyées à Gemini et le mode direct envoie aussi l'audio. La précision des noms, l'ouverture automatique du portail, les GPIO, le codec jack, les quotas et le streaming radio doivent être testés sur le NEO.

**Ne pas utiliser comme unique réveil critique.** En cas de coupure électrique ou d'horloge invalide, les alarmes peuvent ne pas être déclenchées. Les routines sont séquentielles ; une longue routine peut retarder une autre alarme.

## Contrôles de publication

Compilation Python, syntaxe Bash, tests unitaires et d'intégration simulés, archive source versionnée et empreinte SHA-256. La publication n'est effectuée que si tous ces contrôles passent.

# MANU v0.8.0 · Version candidate

Cible testée — FriendlyARM NanoPi NEO H3, Armbian Debian 13.8 armv7l, Python 3.13, NanoHat OLED sur I²C0 à 0x3c.

## Utilisation

Le paramètre `"awake_eyes": true` conserve le regard et le clignement pendant la veille vocale. Les sourcils indiquent la réflexion et les barres reflètent le volume des paroles. La coupure du micro conserve les paupières fermées. Le rendu s’exécute dans son propre fil dès le démarrage.

Avec `"local_boot": true` et un SSID déjà configuré, le démarrage sans clé laisse le dongle sur le réseau habituel. K1 active temporairement MANU-SETUP. Par défaut le réseau et le portail sont ouverts sans code. K2 ferme cet accès. Si `open_hotspot` vaut false, le code de /var/lib/manu/k1.code sert à rejoindre ce réseau puis à ouvrir le portail sur http://192.168.77.1. Ajoute la clé Gemini, enregistre puis appuie sur K2. K3 lance une conversation en veille, puis interrompt la parole ou l’écoute en cours au prochain appui. La phrase de réveil par défaut est « wesh Manu ».

## Installation et mise à jour

Extraire l’archive dans un dossier distinct et lancer `sudo bash install.sh` via Ethernet. Le script peut redémarrer la carte. Conserver une copie privée des réglages et de la base SQLite, ainsi que l’ancienne version du programme. Ne pas publier ces fichiers. Aucun changement de schéma n’est requis par la v0.8.0.

Le paquet Debian python3-cbor2 évite la compilation de Rust sur le H3. Le script scripts/vosk_arm.py retire uniquement la demande de pile exécutable de la bibliothèque ARMv7 connue de Vosk 0.3.45, après contrôle de son SHA-256. Une bibliothèque déjà corrigée est laissée intacte. Une autre version demandant une pile exécutable arrête l’installation. Une réinstallation de Vosk peut nécessiter de relancer le script.

Si l’entrée analogique H3 est utilisée et que la capture échoue, vérifier `amixer -c Codec sget Mic1`. Pour activer cette entrée et mémoriser le réglage, exécuter `sudo amixer -c Codec sset Mic1 cap` puis `sudo alsactl store Codec`. Pour un micro USB, sélectionner le matériel dans K1.

## Correctifs et contrôles

- La boucle audio laisse progresser la réception Gemini lorsque les blocs sont déjà en mémoire. La fin de session attend l’écriture SQLite en cours.
- La reconnaissance applique la même marge de séparation au réveil, à l’inscription et en conversation.
- Les recherches SQLite sans FTS5 traitent les résultats progressivement. Le planificateur évite de relire les listes de réveils en veille. L’OLED évite les trames identiques.
- L’association Wi-Fi existante est préservée. Le service peut réutiliser un profil NetworkManager portant le nom du SSID.
- Le diagnostic audio vérifie la présence de matériel pour le choix automatique. Les réglages sont synchronisés avant remplacement et le portail accepte les saisies accentuées sans exception.

Les contrôles matériels concernent la détection et les flux numériques. La qualité acoustique, le rendu visuel, les pressions physiques et la conversation Gemini restent à confirmer. Les essais ont été réalisés par étapes sur la carte, sans réexécuter une installation complète sur une deuxième carte vierge.

## Réveil vocal et pupilles

Pendant la veille, avec la phrase par défaut, le détecteur Vosk local utilise une grammaire dédiée à « Wesh Manu », « Salut Manu » et « Bonjour Manu ». Prononcer la formule puis faire une courte pause. Le mode de reconnaissance générale reste utilisé pour les réponses et les phrases personnalisées. La détection du réveil ne constitue pas une authentification. Le journal signale le réveil sans enregistrer le texte prononcé.

Deux pupilles noires suivent le centre des yeux ouverts. Leur diamètre diminue pendant les clignements. Le sourire conserve ses arcs. La fermeture du processus micro vide le tampon audio pour éviter un blocage à la transition vers la réponse.

## Inscription et reconnaissance vocale

Programme l’apprentissage d’un profil dans Personnes ou demande explicitement « apprends ma voix ». Si MANU te demande ton prénom, dis « Je m’appelle Pierre » en remplaçant Pierre par ton prénom. Le détecteur utilise une première liste de prénoms courants puis une nouvelle tentative en dictée libre si besoin. MANU prononce le prénom proposé avant de demander ton accord. Si le prénom est incorrect, réponds « non ». Sans accord explicite, aucun nouveau profil n’est enregistré.

Après accord, répète chacune des trois phrases en attendant la fin de chaque consigne. La première et la troisième sont identiques pour comparer deux prises. Si une prise est trop courte ou incohérente, MANU la redemande. Attends « Profil enregistré » avant de relancer le réveil.

Une formule de réveil courte ne suffit pas toujours à identifier la personne. Dans ce cas, MANU répond en invité sans relancer l’inscription. La reconnaissance du profil peut se faire sur la question suivante en mode protégé.

## Voix, interface et continuité

Le personnage par défaut utilise la voix Puck et le registre « Pote chambreur ». Les trois salutations Puck ont été générées avec Gemini Live. Les autres clips locaux de manu/voice_fr ont été synthétisés avec [Piper](https://github.com/rhasspy/piper/releases/tag/2023.11.14-2) et [fr_FR-siwis-low](https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/siwis/low). Le [corpus SIWIS](https://datashare.is.ed.ac.uk/handle/10283/2353) est sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Les annonces dynamiques locales non préenregistrées utilisent encore eSpeak NG.

Le portail utilise GET /api/status et POST /api/settings. La seconde route accepte les champs de formulaire et un jeton CSRF généré par la page. Les secrets ne figurent pas dans les réponses. Les réglages avancés restent sous /advanced.

En cas de perte de connexion, la même voix et le même profil sont réutilisés. Une question textuelle complète sans audio de réponse ni appel d’outil peut être renvoyée. Après un début de parole ou une action, la question n’est pas rejouée automatiquement. Une coupure peut être perceptible. L’audio direct partiel ne peut pas être repris. Les quotas restent partagés à l’échelle du projet Google.

Les contrôles ont inclus une ouverture de session pour chacune des dix clés, une réponse audio réelle sur une clé secondaire et des coupures simulées. Les clés utilisateur restent exclusivement sur la carte dans le cadre du déploiement, hors du code distribué.

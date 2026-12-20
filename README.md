<div align="center">

# ◕ ◕ MANU

**Ton petit compagnon vocal, 100 % francophone.**

NanoPi NEO · NanoHat OLED · Gemini Live · Python · Mémoire locale

[![Tests](https://github.com/s00r1/MANU/actions/workflows/tests.yml/badge.svg)](https://github.com/s00r1/MANU/actions/workflows/tests.yml)
![Version](https://img.shields.io/badge/version-0.9.8-20B2AA)
![Architecture](https://img.shields.io/badge/ARM-32%20bits-334155)
[![Licence](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)

[Installation](#installation) · [Clés Gemini](#cles-gemini) · [Configuration K1](#configuration-k1) · [Utilisation](#utilisation) · [Dépannage](#depannage)

</div>

> [!IMPORTANT]
> Carte cible unique : **FriendlyELEC NanoPi NEO première génération, Allwinner H3, ARMv7 32 bits**, de préférence 512 Mo. Pas NEO2, NEO Air, NEO Core ni NEO3. MANU 0.9.8 est une version de développement : tests logiciels automatisés, validation matérielle partielle. Voir les [notes v0.9.0](docs/RELEASE-v0.9.0.md).

## Parler à MANU

Dis « Wesh Manu » ou appuie sur K3. Attends la courte salutation avant de poser ta question. K3 interrompt la réponse. Les yeux sont plus étroits en veille, grands ouverts pendant l’écoute et surmontés de sourcils mobiles pendant la réflexion. Un point blanc pulse sous les yeux quand MANU attend ta réponse. Sous les yeux, les barres suivent le niveau du son joué. Aucun texte n’est affiché sur l’OLED.

La voix en ligne par défaut est Puck. Le personnage « Pote chambreur » tutoie, parle familièrement et aime les vannes. Dans K1, la page d’accueil regroupe la voix, le volume, la conversation et le réseau. Dans Tous les réglages, ouvre Voix pour changer le ton. Les profils individuels ont priorité sur les valeurs générales.

Le mode Profils vocaux traite localement la parole et transmet du texte. Le mode Audio direct envoie le son à Gemini et garde un profil fixe. Les trois accueils Puck sont préenregistrés avec cette voix. Les autres voix nécessitent le réseau. Sans clé active, seules les fonctions locales restent disponibles.

## Ce que sait faire MANU

| 🎙️ Conversation | 👀 Visage | 🧠 Mémoire |
| --- | --- | --- |
| Gemini Live en français, réveil vocal local, voix configurable | Clignements, regards, expressions et réaction au signal audio | SQLite, recherche par sujet, préférences et profils individuels |
| ⏰ Réveils | 🎵 Médias | ⚙️ Configuration |
| Minuteurs, rappels, répétitions et suites d'actions | Fichiers audio locaux et radios Internet configurées | Portail K1, audio jack/USB, réseau Wi-Fi, clés API, diagnostics |

```mermaid
flowchart LR
    M[Micro USB ou analogique] --> N[NanoPi NEO]
    N --> V[Vosk local]
    V --> N
    N <--> G[Gemini Live]
    N <--> S[(Mémoire et scénarios SQLite)]
    N --> O[NanoHat OLED]
    N --> A[Jack ou enceinte USB]
    P[Téléphone - portail K1] <--> N
```

## Matériel

| Élément | Préconisation |
| --- | --- |
| Carte | NanoPi NEO H3, 512 Mo recommandés ; 256 Mo non validés |
| Visage | NanoHat OLED 128 × 64, I²C0, adresse par défaut 0x3c, pilote SSD1306 |
| Alimentation | 5 V stable, capacité adaptée aux périphériques USB ; hub alimenté si nécessaire |
| Stockage | microSD fiable de 16 Go minimum (32 Go conseillés) |
| Réseau | Ethernet pour l'installation ; dongle Wi-Fi Linux compatible mode AP/nl80211 |
| Micro | Micro USB Audio Class, ou entrée analogique réellement détectée |
| Haut-parleur | Enceinte **amplifiée** sur jack 3,5 mm du NanoHat ou enceinte USB Audio Class |
| Téléphone | Android/iOS, navigateur ; aucune application à installer |

Le connecteur USB d'une enceinte peut ne servir qu'à l'alimentation. Dans ce cas, brancher aussi son câble jack et sélectionner la sortie analogique. Le jack ne fournit pas une puissance suffisante pour un haut-parleur passif.

Documentation constructeur : [NanoPi NEO](https://wiki.friendlyelec.com/wiki/index.php/NanoPi_NEO) · [NanoHat OLED](https://wiki.friendlyelec.com/wiki/index.php/NanoHat_OLED).

<a id="installation"></a>

## 01 / Installation complète

### Étape 1 — Préparer Armbian

**Image recommandée : Armbian Debian 13 Trixie Minimal (CLI), noyau current, carte NanoPi Neo (H3, armhf).** Choisir l'image actuelle proposée pour cette carte ; les builds communautaires évoluent et la compatibilité réelle doit être vérifiée. Le build du 20 novembre 2026 affiche un noyau current 6.18.64 sur la fiche officielle. Ne pas choisir une image NEO2, arm64, ni un bureau graphique. Si le téléchargement semble anormalement petit, ne pas flasher : vérifier l'intégrité SHA et choisir une image valide via l'outil officiel.

| Téléchargement | Lien |
| --- | --- |
| Image du NEO H3 | [Page officielle Armbian NanoPi Neo](https://armbian.com/boards/nanopineo) |
| Outil pour flasher la carte | [Armbian Imager](https://imager.armbian.com/) |
| Instructions officielles | [Guide Armbian](https://docs.armbian.com/User-Guide_Getting-Started/) |

1. Télécharge et lance Armbian Imager sur ton ordinateur.
2. Choisis la carte **NanoPi Neo**, Debian 13 Trixie Minimal (CLI). Tu peux aussi télécharger manuellement l'image `.img.xz` et son fichier SHA depuis la fiche de la carte.
3. Insère ta microSD, sélectionne-la et vérifie que ce n'est pas le disque de ton ordinateur. Le flash efface son contenu.
4. Si l'outil le permet, configure un nom de machine (`manu`), un compte administrateur et son mot de passe ; sinon fais-le au premier démarrage.
5. Lance l'écriture et la vérification, puis éjecte la microSD.
6. NanoPi hors tension, monte le NanoHat OLED. Insère la microSD, branche Ethernet, dongle Wi-Fi, micro et enceinte, puis l'alimentation.

### Étape 2 — Premier démarrage et connexion SSH

Récupère l'adresse IP attribuée au NanoPi dans l'interface de ta box. Attends que le premier démarrage soit terminé. Depuis PowerShell, Terminal macOS ou Linux :

```bash
ssh root@ADRESSE_IP_DU_NANOPI
```

Sur une image standard sans préconfiguration, le mot de passe initial est `1234`. Armbian te demande de le changer et de créer un utilisateur normal. Si tu as préconfiguré un compte, connecte-toi directement avec ce compte. Ne conserve pas de mot de passe par défaut.

Guide : [première connexion Armbian](https://docs.armbian.com/getting-started/first-boot-and-login/).

Vérifie que la carte et l'OS sont les bons :

```bash
tr -d '\000' </proc/device-tree/model; echo
uname -m
cat /etc/os-release
free -h
```

Résultat attendu : **NanoPi NEO**, `armv7l`, Debian 13. Utilise Ethernet pour toute installation ou mise à jour : K1 déconnecte le dongle Wi-Fi.

### Étape 3 — Installer MANU en une commande

Pour installer la v0.9.8 en préparation, extrais son archive puis lance `sudo bash install.sh` depuis le répertoire contenant ce script. Garde Ethernet connecté pendant le redémarrage. Vérifie que le fichier `manu/__init__.py` indique 0.9.8.

La commande suivante installe la branche par défaut de GitHub. Sa version peut différer de celle de cette archive.

```bash
sudo apt update && sudo apt install -y git && git clone https://github.com/s00r1/MANU.git && cd MANU && sudo bash install.sh
```

Si tu es connecté en root et que sudo n'est pas installé, retire les occurrences de `sudo`.

Le script effectue automatiquement :

- vérification de la carte H3 et de l'architecture 32 bits ;
- installation de Python, des dépendances ALSA, GPIO, I²C, Wi-Fi, mpv et synthèse locale ;
- environnement Python isolé, téléchargement des modèles Vosk français et reconnaissance d'interlocuteur ;
- activation de l'overlay I²C0 et, si fourni par le noyau, de l'overlay `analog-codec` pour la prise jack ;
- arrêt des services NanoHat OLED connus qui entreraient en conflit ;
- détection du dongle Wi-Fi, installation du service systemd et démarrage automatique ;
- redémarrage si les overlays changent ou si I²C0 n'est pas encore disponible.

**Aucun script FriendlyELEC supplémentaire à lancer :** MANU pilote directement le NanoHat et les trois boutons. Ne pas installer le vieux daemon OLED par-dessus MANU.

> [!NOTE]
> Les modèles vocaux nécessitent une connexion Internet lors de leur installation. La compatibilité de Vosk armv7l est prévue, mais la consommation réelle de mémoire du NEO et les pilotes du noyau restent à vérifier. Le script s'arrête sur erreur au lieu d'annoncer une installation réussie.

<details>
<summary>Vérifier l'installation et le matériel après le redémarrage</summary>

```bash
sudo systemctl status manu --no-pager
sudo journalctl -u manu -b -n 100 --no-pager
i2cdetect -l
sudo i2cdetect -y 0
aplay -l
arecord -l
iw dev
```

Sur le bus I²C0, l'adresse attendue est 0x3c (ou UU si le noyau la réserve). La carte son analogique H3 peut apparaître comme `Codec`, `sun8i-codec` ou un nom voisin. Le nom exact dépend du noyau.

</details>

<a id="cles-gemini"></a>

## 02 / Obtenir une clé Gemini Live

1. Sur ton téléphone ou ton PC avec Internet, ouvre **[Google AI Studio - Clés API](https://aistudio.google.com/apikey)**.
2. Connecte-toi à Google. Accepte les conditions si nécessaire.
3. Choisis le projet autorisé ou celui proposé par AI Studio, puis clique sur **Créer une clé API** (ou Create API key).
4. Copie la clé et conserve-la en privé. Ne la publie jamais dans un dépôt, un ticket ou une capture d'écran.
5. Vérifie que le modèle Live proposé est accessible à ton projet : [Live API](https://ai.google.dev/gemini-api/docs/live-api), [tarifs](https://ai.google.dev/gemini-api/docs/pricing), [quotas](https://aistudio.google.com/rate-limit).
6. Dans MANU, appuie sur K1, ouvre Conversation, colle la clé et enregistre.

Modèle par défaut de MANU : `gemini-3.8-live`. Le champ est modifiable si Google remplace le modèle ; il faut utiliser un identifiant **Live natif audio** pris en charge par le projet. Documentation : [gestion des clés](https://ai.google.dev/gemini-api/docs/api-key).

### Gestion de plusieurs clés

Tu peux ajouter une ou plusieurs clés (une par ligne), remplacer la liste ou retirer individuellement une clé. Les valeurs existantes ne sont pas renvoyées dans le HTML.

```mermaid
flowchart TD
    A[Conversation en français] --> B{Clé active disponible ?}
    B -->|Oui| C[Gemini Live]
    C -->|Quota 429 / RESOURCE_EXHAUSTED| D[Mettre la clé en pause]
    D --> B
    B -->|Non| E[Commandes locales et réveils]
    C -->|Conversation| F[(Mémoire locale par profil)]
    F --> C
```

- Les erreurs quota entraînent une pause, qui respecte Retry-After ou retryDelay si présent ; sinon délai progressif à partir de cinq minutes.
- La clé suivante disponible est choisie automatiquement ; la voix, le profil et les souvenirs sont rechargés.
- Les erreurs d'authentification désactivent la clé jusqu'au redémarrage du service ou remplacement. Un changement de mode K1/K2 ne réinitialise pas les pauses.
- Les scénarios partagent le même gestionnaire de clés. Si tout est indisponible, les fonctions locales continuent.
- Les quotas Google sont **par projet**, pas par clé. Utiliser uniquement des projets et clés autorisés, sans contourner les limites du fournisseur. Gratuit ne veut pas dire illimité ; ne pas activer de facturation si tu souhaites rester strictement à 0 €.
- Une reconnexion peut couper une phrase. Les transcriptions conservées restent disponibles, mais les paquets audio perdus ne sont pas récupérables.

<a id="configuration-k1"></a>

## 03 / Configuration depuis le téléphone

| Bouton | Effet |
| --- | --- |
| **K1** | Ferme la conversation et ouvre le réseau MANU-SETUP, sans mot de passe Wi-Fi par défaut |
| **K2** | Ferme le portail, rejoint le Wi-Fi configuré et lance une conversation sans mot de réveil |
| **K3** | En veille, lance une conversation sans mot de réveil. Pendant un échange, interrompt la voix et revient en veille |

Par défaut, au premier démarrage sans clé, MANU ouvre automatiquement le mode K1. L’écran affiche uniquement les yeux, même pendant la configuration et les alarmes. En mode ouvert, les réglages apparaissent directement. Toute personne à portée peut rejoindre le réseau, consulter les historiques et modifier les réglages. Ferme le portail avec K2 dès que tu as terminé.

1. Sur ton téléphone, rejoins **MANU-SETUP** sans mot de passe Wi-Fi (par défaut).
2. Ouvre le portail captif proposé. S'il ne s'affiche pas, reste connecté malgré l'absence d'Internet, puis ouvre [http://192.168.77.1](http://192.168.77.1).
3. La page des réglages s’ouvre sans code en mode ouvert.
4. Renseigne ton Wi-Fi domestique, ta ou tes clés et les paramètres voulus.
5. Clique sur **Enregistrer**.
6. Appuie sur K2. L'assistant utilise tes réglages et attend la phrase de réveil.

### Toutes les rubriques

| Rubrique | Paramètres |
| --- | --- |
| Wi-Fi | SSID, mot de passe, interface Linux |
| Gemini | Modèle Live, clés multiples, état, recherche Google optionnelle |
| Personnalité | Nom, voix, tonalité, débit, style de langage français, réveil/veille |
| Personnes | Profils, consentement et apprentissage vocal, personnalité par profil, historique et mémoire |
| Audio | Micro détecté, sortie jack ou USB, gains et volumes, test micro et enceinte |
| Visage | Forme, luminosité, fréquence des clignements, expressivité, aperçu OLED |
| Musique | Radios et fichiers locaux |
| Heure & réveils | Fuseau horaire, date, horloge, alertes, scénarios visuels, répétitions |
| Diagnostic | Version, architecture, périphériques, réseau, clés sans secrets, stockage |

### Réglages du son : jack ou USB

Branche ton matériel, ouvre K1, puis la section **Audio et matériel**. Le menu est généré à partir des périphériques ALSA réellement présents (`arecord -l`, `aplay -l`). Les noms stables `plughw:CARD=...,DEV=...` évitent de dépendre de l'ordre des cartes USB.

- **Microphone à utiliser** : choisis le micro USB détecté ou l'entrée analogique. Si aucun périphérique réel n'est affiché, vérifier la connexion.
- **Sortie son** : choisis « Jack 3,5 mm du NanoHat » si le codec analogique est détecté, ou « Enceinte USB » si un périphérique USB audio est détecté. « Automatique (ALSA) » et les options avancées restent possibles.
- Ajuste le gain numérique micro, le seuil anti-bruit, les volumes de la voix, de la musique et des réveils.
- **Tester le haut-parleur** émet un signal avec les réglages sélectionnés ; **Tester le micro** enregistre trois secondes, mesure le niveau et rejoue l'échantillon sur la sortie choisie. Aucun son de test n'est envoyé à Gemini ni conservé.
- Enregistre, puis K2 pour appliquer les choix. Pour détecter un nouvel appareil, branche-le puis recharge K1.

Le volume logiciel n'est pas le volume matériel. Si le jack reste silencieux, ouvre `alsamixer`, touche F6, choisis le codec H3, vérifie les canaux et enlève la sourdine si nécessaire. L'overlay `analog-codec` doit être disponible sur le noyau. Aucun haut-parleur USB n'est inventé si aucun périphérique n'est reconnu.

<a id="utilisation"></a>

## 04 / Parler avec MANU

Réveil par défaut : **« Wesh Manu »**. Mise en veille : **« Ta gueule wesh »**. Les deux phrases sont modifiables depuis K1 ; les anciens réglages sont conservés. Les phrases sont personnalisables ; un mot très argotique peut être mal reconnu par Vosk, choisir une formule claire en cas de difficulté.

| Commande | Fonction |
| --- | --- |
| Wesh Manu, raconte-moi une blague | Discussion IA |
| Souviens-toi que je préfère le jazz | Mémoire individuelle |
| Réveille-moi demain à 7 heures | Réveil local |
| Dans 1h15, donne-moi la météo puis les infos puis RTL2 | Scénario |
| Fais un clin d'œil | Animation |
| Joue la radio RTL2 | Radio configurée |
| Encore cinq minutes | Report d'alarme |
| Arrête la musique | Arrêt du lecteur |

<details>
<summary>Reconnaissance des interlocuteurs et mémoire</summary>

Dans Personnes, crée un profil avec son prénom et ses réglages individuels, puis enregistre. Appuie sur K2 : MANU demande l'accord oral de la personne puis lui fait répéter trois phrases. Attends « Profil enregistré » avant de réessayer. Pour un profil existant, utilise l'option d'enregistrement de la voix. Les voix inconnues peuvent également être inscrites automatiquement après accord. Le NanoHat affiche la progression. Les empreintes vocales numériques restent locales. À chaque réveil, MANU compare les empreintes ; une voix ambiguë est traitée comme invité. En mode protégé, MANU ouvre automatiquement une session distincte lorsqu'une nouvelle voix est détectée. Une phrase trop courte ou incertaine est traitée comme invité. Ce mécanisme n'est pas une authentification sûre.

Les transcriptions, préférences et souvenirs sont sauvegardés dans SQLite et les réglages locaux. Les anciennes conversations peuvent être recherchées par sujet. Les invités n'ont pas de mémoire persistante par défaut. Les profils peuvent être modifiés, exportés ou supprimés. Les échanges vocaux actifs sont envoyés à Gemini : informer les personnes concernées.

</details>

<details>
<summary>Créer des réveils, des alertes et des scénarios</summary>

L'heure et le fuseau horaire sont réglables dans K1 (Europe/Paris par défaut). Utiliser la synchronisation NTP de préférence. Les réveils peuvent être ponctuels, quotidiens ou certains jours de la semaine. MANU enregistre les programmes localement. Un scénario peut comporter jusqu'à 12 actions ordonnées : sonnerie, annonce vocale, blague, météo, actualités, consigne IA, musique/radio, arrêt musique et pause.

Exemple : « Demain à 7h30, donne-moi la météo de Nantes, les infos, raconte-moi une blague puis lance RTL2 ». Les actualités et la météo sont recherchées au moment prévu avec la recherche sans clé supplémentaire lorsqu’elle est activée et disponible. Hors connexion, les sonneries restent disponibles. Les annonces vocales dynamiques demandent Gemini.

Une longue routine peut retarder une autre alarme. Le NEO sans RTC et sans Internet peut perdre l'heure après coupure de courant : vérifier l'heure avant d'utiliser MANU comme réveil important. Pas de garantie de réveil quand le NanoPi est éteint.

</details>

<details>
<summary>Musique et radio</summary>

Copie les fichiers MP3, FLAC, WAV, OGG, M4A ou OPUS dans `/var/lib/manu/music` (accès administrateur). Configure les stations dans K1, une par ligne : `Nom | https://adresse-du-flux`. RTL2 est préconfigurée avec un flux à vérifier si la station change son URL. MANU utilise mpv pour la lecture. Il n'inclut ni Spotify, ni Deezer, ni YouTube. Une radio exige Internet. 

</details>

## 05 / Mises à jour

Depuis le dossier du dépôt déjà cloné :

```bash
cd ~/MANU
git pull --ff-only
sudo bash install.sh
```

Le script sauvegarde les réglages et la mémoire dans `/var/backups/manu` avant mise à jour. Les modèles et fichiers musicaux ne sont pas recopiés dans la sauvegarde. Ces archives peuvent contenir des secrets : ne jamais les envoyer sur GitHub.

La branche main contient la version de développement la plus récente. Les [Releases](https://github.com/s00r1/MANU/releases) correspondent à des versions figées lorsqu'elles sont publiées.

<a id="depannage"></a>

## 06 / Dépannage

| Problème | Vérification |
| --- | --- |
| OLED noir | `i2cdetect -l`, `sudo i2cdetect -y 0`, journal ; vérifier le branchement hors tension |
| K1/K2 inactifs | Vérifier GPIO 0/2/3 (PA0/PA2/PA3), polarité et `gpioinfo` |
| Jack absent | `aplay -l`, overlay analog-codec disponible, `alsamixer` |
| Micro absent | `arecord -l`, compatibilité USB Audio Class, alimentation |
| Hotspot absent | `iw list` (mode AP), `iw dev`, diagnostic réseau |
| Pas de pop-up | Ouvrir manuellement http://192.168.77.1 |
| Pas de réponse IA | Vérifier modèle Live, clés, quotas, connexion et heure |
| Réponse en écho | Laisser le demi-duplex actif ; le full-duplex exige une annulation d'écho adaptée |
| Manque de RAM | `free -h`, réduire les services concurrents ; privilégier un NEO de 512 Mo |

Commandes de récupération depuis Ethernet :

```bash
sudo systemctl restart manu
sudo journalctl -u manu -f
sudo systemctl kill --kill-whom=main -s SIGUSR1 manu  # K1
sudo systemctl kill --kill-whom=main -s SIGUSR2 manu  # K2
sudo systemctl kill --kill-whom=main -s SIGALRM manu  # K3
```

## 07 / Confidentialité et état du projet

Les réglages, clés, mots de passe, profils et bases sont dans `/var/lib/manu`, protégés par les permissions locales mais pas chiffrés au repos. Le portail est accessible uniquement en mode K1. Le Wi-Fi est ouvert par défaut, sans code d’administration. Attention : les échanges HTTP ne sont pas chiffrés sur un réseau ouvert ; active WPA2 dans K1 pour configurer des secrets hors d’un lieu de confiance. Ne pas exposer ce portail sur Internet. K3 lance une conversation en veille. Pendant un échange, K3 arrête la discussion et réactive l’écoute locale du mot de réveil ; ce n’est pas une coupure électrique du micro.

MANU fonctionne en demi-duplex par défaut ; l'annulation d'écho logicielle, la validation matérielle complète ne sont pas finalisées. Les tests simulent les périphériques et les erreurs API. Ils ne garantissent pas la latence réelle, les GPIO, l'activation du codec sur chaque noyau ou l'accès à Gemini. Les quotas et les tarifs dépendent du projet.

## Développement

```bash
python3 -m compileall -q manu
bash -n install.sh
python3 -m unittest discover -v
python3 -m manu.main --demo --data ./demo-data
```

Le mode démo ouvre le portail sur http://127.0.0.1:8080 et affiche son code dans le terminal. Il ne nécessite pas de NanoPi. La [CI GitHub Actions](https://github.com/s00r1/MANU/actions) teste le code à chaque modification.

| Module | Rôle |
| --- | --- |
| `manu/main.py` | Orchestration K1/K2/K3 |
| `manu/hardware.py`, `face.py` | OLED, GPIO et animations |
| `manu/audio.py`, `local.py` | Périphériques, signal, Vosk et médias |
| `manu/live.py`, `reliability.py` | Gemini, outils et reconnexions |
| `manu/core.py`, `memory.py` | Profils, mémoire et clés |
| `manu/alarms.py`, `scenarios.py` | Programmations et routines |
| `manu/portal.py`, `diagnostics.py` | Portail et diagnostic |

[Historique de développement jusqu'à v0.4.0](docs/ARCHIVE-v040.md) · [Licence MIT](LICENSE)

<div align="center">

**MANU · Un petit robot, beaucoup de personnalité.**

</div>

## Interruption locale et recherche Internet

Dis « Manu stop » pour interrompre une conversation pendant l’écoute, une recherche ou la lecture. Le détecteur local partage le micro USB avec la conversation. La commande suit le même chemin que K3 et coupe aussi la radio. Une demande réseau déjà partie peut se terminer en arrière-plan, son résultat est abandonné. Une action déjà exécutée reste effective.

Ouvre K1, puis **Conversation → Phrase d’arrêt immédiat**. Choisis des mots français distincts du réveil et enregistre. La reconnaissance dépend du vocabulaire Vosk et de l’acoustique. K3 reste disponible. L’ancienne phrase de mise en veille reste configurable dans les réglages avancés.

La recherche Internet est activée par défaut. Dans les réglages avancés de Gemini, l’option **Recherche web sans clé supplémentaire** est indépendante de la recherche Google native de Gemini. Les requêtes utilisent des services publics sans création de compte supplémentaire. Gemini Live conserve ses clés et quotas pour la conversation vocale.

- « Cherche sur le web le site officiel de FriendlyELEC. »
- « Quelle météo fera-t-il à Nantes demain matin ? »
- « Donne-moi les dernières infos de l’OM et le prochain match de championnat du FC Nantes. »
- « Quand commencent les prochaines vacances scolaires à Nantes ? »

Les 36 catégories regroupent la recherche générale et des sources spécialisées. [Firecrawl](https://www.firecrawl.dev/search) fournit les extraits web. Les solutions de repli incluent Wikipédia, DuckDuckGo Instant Answers et Wiby. Actualités via RSS, dont Franceinfo, Le Monde, France 24 et Google Actualités. Sport via ESPN et Jolpica. Météo, mer et air via [Open-Meteo](https://open-meteo.com/en/pricing). Autres domaines via les données publiques françaises, la Banque mondiale, Frankfurter, Nager.Date, USGS, Wikidata, Wiktionnaire, Crossref, OpenAlex, Open Library, Internet Archive, TVmaze, iTunes, GitHub, Stack Overflow, Hacker News, npm et Open Food Facts.

Les fournisseurs reçoivent les mots clés ou les paramètres utiles, par exemple la ville. Évite de demander une recherche sur des données confidentielles. Les résultats sont gardés temporairement en mémoire vive. Les articles complets ne sont pas téléchargés. Le modèle reçoit des extraits ou des données structurées et doit préciser si les preuves manquent. Des quotas, indisponibilités et erreurs de transcription restent possibles. Pour les usages commerciaux, vérifier les licences de chaque service.

## Démarrage automatique

Le service systemd manu.service démarre avec la carte. Avant le lancement, bootcheck.py peut restaurer les modules Python vides ou absents depuis une copie locale de la version installée. Les réglages, profils et clés restent séparés. Si le NanoHat OLED n’est pas encore prêt, le programme réessaie toutes les trois secondes. L’installation synchronise les fichiers sur la carte avant le redémarrage.

Pour contrôler un démarrage, utiliser `systemctl status manu` et `journalctl -b -u manu`. Le message « OLED actif, première image envoyée » confirme le premier transfert à l’écran. Toujours laisser le système terminer son arrêt avant de retirer l’alimentation.

## Regard animé

Les pupilles suivent la direction du regard sur les deux axes. Elles se dilatent lorsque les yeux s’ouvrent davantage et se recentrent pendant l’écoute. Le mouvement est calculé par le moteur OLED, sans caméra.

## Radio mondiale et boutons

Pendant la diffusion, K1 diminue le volume de dix points, K2 l’augmente de dix points et K3 arrête la lecture. Une fois la radio arrêtée, K1 ouvre de nouveau les réglages. Le volume de la radio et celui de la voix sont mémorisés séparément. « Baisse ta voix » ajuste la voix de MANU même si la radio est active. « Baisse le son » agit sur la source active. Le curseur dans K1 reste disponible pour la voix.

Dis « mets une radio jazz du Japon », « une radio en arabe au Maroc » ou « mets une radio de samba du Brésil ». Les favoris sont prioritaires si leur nom correspond. Le moteur recherche ensuite par nom, style, langue et pays dans [Radio Browser](https://docs.radio-browser.info/). Gemini interprète les demandes complexes. Le service d’annuaire reçoit les critères de recherche. Les mots de passe, profils et enregistrements du micro ne lui sont pas transmis.

Pour « mets une radio de rap français », MANU privilégie Générations Rap FR, Skyrock 100 % français et Générations Rap FR Gold. Si un flux est indisponible, MANU peut essayer deux autres résultats. Si la lecture échoue, il peut proposer une station de remplacement. Réponds « oui », « une autre » ou « non merci » dans la minute qui suit. Un pays, un style ou une langue ne garantit pas de résultat. Les restrictions régionales et certains formats peuvent empêcher la lecture.

## Radio et réglages à la voix

Dis « mets la radio » ou « mets de la musique française à ton choix ». MANU choisit Chante France. Le catalogue comprend aussi FIP et FIP Rock. Le lecteur mpv doit confirmer le démarrage du flux. Une autre adresse est essayée si le flux principal de Chante France échoue.

Pendant la diffusion, dis « Wesh Manu », attends que le son baisse, puis donne une commande dans les sept secondes. Essaie « baisse le son », « monte le volume », « coupe la radio », « parle plus grave », « parle en anglais » ou « passe en mode franco-arabe ». K3 coupe aussi la radio. Le volume évolue par pas de dix points et reste séparé de celui des réponses.

En conversation, donne la commande directement. Les réglages généraux sont enregistrés. Les préférences individuelles gardent la priorité. La langue et la tonalité concernent les prochaines réponses de MANU. La station garde sa propre voix. Les commandes locales restent en français. La hauteur de voix demandée à Gemini peut varier.

## Style franco-arabe

Dans K1, sélectionne **Style de langage → Franco-arabe** et enregistre. MANU peut alors glisser des expressions comme « salam », « wallah » ou « yallah » selon la situation, en gardant la voix et le caractère choisis. Le registre personnel reste prioritaire sur le réglage général.

## Quand parler et quand attendre

Le point sous les yeux indique que MANU écoute. Pose ta question normalement. En mode Profils vocaux, la pause cible est de 0,8 s, de 1,1 s après une hésitation ou de 1,4 s après certains mots annonçant une suite. « Réponds » peut la ramener à 0,2 s si la transcription partielle le reconnaît. Les sourcils indiquent le traitement et les barres suivent la voix. Le délai de calcul local et le réseau s’ajoutent à la pause.

Tu peux finir par « réponds » pour écourter la pause dès que le mot apparaît dans la transcription partielle. Par exemple, « Quelle heure est-il, réponds ». Le mot seul sans question en cours ne rejoue aucune ancienne demande. K3 interrompt la discussion. En audio direct, Gemini gère la pause et MANU signale la fin du flux si la transcription reçue se termine par « réponds ».

Les annonces, y compris les libellés de rappels à lire, passent par Gemini dans la voix choisie. En cas de panne, aucune synthèse robotique ne prend le relais. Les anciennes voix locales sont conservées dans les sources pour les essais.

### Sortie jack du NanoPi

Dans K1, choisis le registre, son intensité, le caractère et l’intonation. L’exemple illustre le registre. Gemini interprète les consignes à chaque nouvelle conversation. Les réglages individuels restent prioritaires.

La version 0.9.8 commence la lecture par environ 908 ms de silence sans bip. Les premiers échantillons de la voix restent intacts. La fin conserve 240 ms de silence. Cette amorce est utilisée pour les réponses, les annonces et les salutations. Avec le gain USB au maximum, le retour acoustique de la sortie jack peut dépasser largement le niveau numérique envoyé. MANU tient compte des 500 dernières millisecondes de référence pour éviter de s’interrompre seul. Pendant la lecture, une voix faible ou éloignée peut ne pas suffire pour interrompre MANU. K3 reste disponible.

### Reprendre la parole

Sur Debian 13 avec les bibliothèques SpeexDSP et WebRTC installées, MANU garde le micro ouvert pendant le traitement et la lecture. Il compare le son du micro à la sortie audio et cherche plusieurs blocs de parole consécutifs. En cas de reprise, il abandonne la réponse courante et conserve en RAM le début de la nouvelle phrase. Une action déjà exécutée, comme un réveil créé, reste effective. Si les bibliothèques manquent, la coupure pendant la lecture reste disponible via K3. La voix de quelqu’un d’autre peut également interrompre la conversation. Le profil est réévalué pour la nouvelle demande.

## Démarrage local en v0.9.0

Pour garder un réseau Wi-Fi déjà configuré sans clé Gemini, renseigne `wifi_ssid`, `interface` et `"local_boot": true` dans `/var/lib/manu/settings.json` avec le service arrêté. NetworkManager peut conserver seul le secret du réseau. Si le réseau est déjà associé, MANU évite de relancer la connexion. K1 reste disponible pour ajouter une clé. Avec `"open_hotspot": false`, le code de /var/lib/manu/k1.code sert de mot de passe WPA2 et de code web. K2 revient en mode vocal.

## Nouveautés 0.6.0 : commandes et caractère

- K1 : réseau ouvert par défaut, portail captif direct sans code ; WPA2 facultatif. L'ouverture automatique dépend d'Android/iOS ; sinon ouvrir http://192.168.77.1. Ne pas saisir de secrets sur un réseau ouvert dans un lieu non fiable.
- K2 : déclenche une discussion locale puis Gemini, sans mot de réveil, après le premier énoncé. Si une inscription est programmée, MANU pose ses questions d'abord.
- K3 : lance un échange en veille, sinon arrête le son et annule la session active, puis revient à l'écoute locale. La latence physique reste à mesurer.
- Une voix inconnue reste invitée. L’apprentissage est lancé sur demande depuis Personnes ou par une demande explicite, avec consentement. Trois réponses locales sont recueillies et comparées avant inscription. Un nom déjà utilisé n'est pas réattribué automatiquement. Refus, ambiguïté ou échec : mode invité. En mode protégé, la reconnaissance a lieu au réveil, à K2 et avant chaque prise de parole ; elle n'est pas une authentification sûre.
- Les profils créés dans K1 sont inscrits au prochain K2 avec consentement oral et trois phrases à répéter. Les réglages de chacun héritent des paramètres généraux ou les remplacent : registre, intonation, hauteur souhaitée, rythme, caractère, tutoiement/vouvoiement, longueur, humour, sarcasme, chaleur, énergie, curiosité, initiative, empathie, formalité et esprit joueur. Le choix du timbre repose sur les voix Gemini ; les autres paramètres sont des consignes au modèle.

## Nouveautés 0.6.0 : conversation multi-interlocuteurs

Le mode **identification protégée** (par défaut) reconnaît localement chaque prise de parole avant de l’envoyer à Gemini sous forme de texte ; la réponse est toujours vocale. Une voix reconnue ouvre ou conserve la session de son profil, une voix différente ferme la session précédente, et une voix incertaine passe en invité. Les empreintes vocales ne sont jamais envoyées au modèle. Une nouvelle voix suffisamment longue peut déclencher l'inscription consentie. Cela ne constitue pas une authentification sûre ni une séparation fiable de voix qui se chevauchent. Les phrases très courtes peuvent être attribuées au profil invité. La reconnaissance locale ajoute une latence de fin de phrase et perd l'intonation originale du micro pour Gemini. On peut désactiver ce mode dans K1 pour retrouver l'audio direct ; dans ce cas le profil reste fixe pendant la session. En mode protégé, la reprise de parole peut interrompre la réponse. K3 termine immédiatement la discussion.

Les diagnostics affichent désormais les temps entre l'envoi d'une demande et le premier audio reçu et le nombre de changements de voix. Les écritures de mémoire s'effectuent hors de la boucle audio ; les erreurs réseau bénéficient de deux nouvelles tentatives maximum, les sessions ne restent pas bloquées indéfiniment sans premier audio et les petits fragments audio invalides sont ignorés. La fréquence OLED est réglable entre 8 et 25 images/s afin d'adapter la charge au H3. Aucune mesure de performance physique n'est encore disponible.

La détection distingue une voix clairement nouvelle d'une voix proche ou ambiguë : les voix ambiguës n'ouvrent pas l'inscription automatiquement. Après un refus ou un échec d'inscription, MANU attend avant de proposer de nouveau l'inscription. K1/K3 effacent les demandes non envoyées. Le portail a une navigation mobile persistante et des réglages avancés dépliables.

## Pré-release versionnée

La pré-release v0.6.0 est publiée par GitHub Actions uniquement après la réussite des tests. Elle contient une archive ZIP et un fichier SHA256SUMS.txt pour vérifier l'intégrité. Voir [notes de version](docs/RELEASE-v0.6.0.md) et [Releases](https://github.com/s00r1/MANU/releases).

## Nouveautés 0.7.0 : discussion collective

MANU conserve un fil commun temporaire des paroles et réponses de la discussion actuelle, même quand les connexions Gemini changent. Il adapte sa voix et son caractère au locuteur identifié, tout en poursuivant le sujet. Dès qu'un autre participant rejoint le fil (y compris une voix ambiguë), les nouvelles sessions collectives ne chargent plus les anciennes conversations ou préférences privées et l'outil de recherche de souvenirs est désactivé. Les paroles personnelles restent sauvegardées dans leur profil ; les réponses collectives ne sont pas recopiées dans la mémoire privée. Le fil commun reste en RAM (4 à 40 tours réglables, texte borné), effacé à la fin de la discussion. Il peut inclure ce que MANU a déjà dit à voix haute avant l'arrivée d'un autre participant. Les noms et les paroles du fil sont transmis à Gemini, pas les empreintes vocales.

Une nouvelle voix suffisamment distincte peut demander explicitement son inscription : prénom, accord explicite, puis au besoin une phrase supplémentaire pour confirmer deux échantillons cohérents. MANU reprend la demande initiale. En cas de doute, l'invité participe sans recevoir les souvenirs privés. Les profils enregistrés apparaissent dans K1 avec leur dernière détection et les paramètres individuels. Le mode groupe et l'inscription rapide sont configurables. Les voix qui parlent en même temps et les phrases trop brèves restent difficiles à distinguer ; aucune identification biométrique n'est garantie.

## Pré-release 0.7.0

[Notes de version](docs/RELEASE-v0.7.0.md) · [Téléchargements officiels](https://github.com/s00r1/MANU/releases/tag/v0.7.0). La publication est conditionnée aux tests et à la vérification ZIP/SHA-256.

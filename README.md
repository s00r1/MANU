[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

![MANU · Un regard, une voix, trois boutons](docs/manu.svg)

<p align="center">
  <a href="https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-FR-v1.0.4.pdf"><b>Télécharger le mode d’emploi · PDF A4</b></a>　·　
  <a href="#installation">Installation</a>　·　
  <a href="#voix">Voix et débit</a>　·　
  <a href="#aide">Dépannage</a>　·　
  <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <img alt="Version 1.0.4" src="https://img.shields.io/badge/MANU-1.0.4-006D67">
  <img alt="Processeur Allwinner H3" src="https://img.shields.io/badge/ARMv7-H3-163751">
  <a href="https://github.com/s00r1/MANU/actions/workflows/tests.yml"><img alt="Tests Python" src="https://github.com/s00r1/MANU/actions/workflows/tests.yml/badge.svg"></a>
</p>

### MANU 1.0.4 · Nom de l’assistant, profils vocaux et YouTube

[**Télécharger le guide utilisateur (PDF)**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-FR-v1.0.4.pdf) · [Le consulter en ligne](docs/MODE%20D%27EMPLOIS.pdf) · [Télécharger MANU (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-v1.0.4.zip) · [Tous les guides (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guides-v1.0.4.zip) · [Release 1.0.4](https://github.com/s00r1/MANU/releases/tag/v1.0.4)

Dans **K1 → Conversation**, tu peux renommer MANU, définir des instructions communes prioritaires et vérifier qui MANU a reconnu lors de la dernière demande. Tu peux aussi demander un morceau sur YouTube en précisant le titre et l’artiste.

**« Wesh Manu, demain à huit heures, donne-moi la météo à Nantes puis lance la radio. »**

MANU est un compagnon vocal francophone pour le **NanoPi NEO v1 H3**. Le NanoHat OLED lui donne un regard. Un point pulse quand il écoute, ses sourcils se lèvent quand il réfléchit et une onde suit sa voix. Une fois la carte configurée, le téléphone peut rester dans ta poche.

Le réveil et les commandes locales utilisent Vosk sur la carte. La conversation et la synthèse vocale en ligne utilisent Gemini Live. Prévois une connexion Internet et une clé compatible pour en profiter.

> **Tu as déjà un MANU installé ?** Commence par [les trois boutons](#boutons). Pour offrir MANU, imprime le [guide de poche](docs/MODE%20D%27EMPLOIS.pdf) en A4 portrait, recto simple, à 100 %. Plie chaque feuille sur les deux pointillés, sans découper. Le volet 16 contient le QR code du dépôt et son adresse complète. Les 16 volets se lisent de gauche à droite, feuille dépliée.

<a id="boutons"></a>
## Trois boutons pour tout retrouver

| Touche | Au quotidien | Pendant la radio ou la lecture sur YouTube |
|:---:|---|---|
| **K1** | Fermer la conversation et ouvrir les réglages | Volume −10 points |
| **K2** | Quitter les réglages, rejoindre le Wi-Fi et ouvrir l’écoute | Volume +10 points |
| **K3** | En veille, commencer à parler. En activité, arrêter la conversation ou l’alarme | Arrêter la lecture |

**Pour parler**, dis « Wesh Manu » ou appuie sur K3. Attends le point d’écoute. Une pause naturelle suffit. Si nécessaire, termine par « réponds ». Pour couper court, dis **« Stop Manu »** ou **« Manu stop »**. Une phrase d’arrêt personnalisée dans K1 remplace ces deux formulations. Après une réponse courte de ta part, MANU attend environ une seconde de silence. Cette attente peut atteindre 2,2 secondes en fin de phrase incomplète. Le mode Audio direct utilise la [détection de fin de parole de Gemini](https://aistudio.google.com/docs/live-api/capabilities). En cas d’écho ou de bruit, K3 agit directement sur l’appareil.

> Pour une lecture complète, demande « Lis tout le texte, jusqu’au dernier mot ». Laisse MANU finir ou interromps-le avec K3. La commande « réponds » est facultative et réservée à ta question. Si la connexion coupe, précise le dernier passage entendu pour reprendre.

### Quelques demandes à essayer

| Envie | Dis à MANU… |
|---|---|
| Discussion | « Explique-moi les marées comme si j’avais dix ans. » |
| Mémoire personnelle | « Souviens-toi que ma radio préférée est FIP. » |
| Décompte | « Mets un minuteur de huit minutes. » |
| Rappel daté | « Le 20 décembre 2027 à 11 h 25, rappelle-moi de reprendre le dossier des visites. » |
| Réveil | « Réveille-moi demain à 7 h. » Puis « Encore cinq minutes. » |
| Recherche | « Cherche les dernières nouvelles du FC Nantes. De quand datent les articles ? » |
| Météo | « Va-t-il pleuvoir à Marseille dimanche matin ? » |
| Radio mondiale | « Mets une radio de rap français. » ou « Trouve du jazz au Japon. » |
| Voix | « Baisse ta voix. » « Parle en anglais. » « Passe en mode franco-arabe. » |
| Regard | « Fais-moi un clin d’œil. » |

Pendant la radio, dis « Wesh Manu », attends la baisse du son, puis donne ta commande dans les sept secondes. « Baisse le son » vise la source active. « Baisse ta voix » règle les réponses de MANU. En cas de flux indisponible, essaie une station proposée ou change de genre.

**Pour écouter un titre sur YouTube**, dis « Fais-moi écouter Papaoutai de Stromae sur YouTube ». MANU joue un seul morceau puis revient en veille. K1 baisse le volume de la musique, K2 l’augmente et K3 arrête la lecture. Si la reconnaissance locale en français comprend mal le titre, essaie le mode **Audio direct** de Gemini.

Sur une carte déjà configurée, mets à jour les sources puis relance `sudo bash install.sh` pour installer `yt-dlp` et `mpv`. La lecture nécessite Internet. MANU transmet les termes de recherche à YouTube sans utiliser de compte personnel. Il diffuse le son des vidéos publiques sans conserver de fichier musical. Certaines vidéos sont indisponibles.

<a id="installation"></a>
## Installer sur une carte neuve

### 1 · Réunir le matériel

| Élément | Configuration cible |
|---|---|
| Carte | FriendlyELEC NanoPi NEO première génération, Allwinner H3, ARM 32 bits |
| Système | Armbian Debian 13 Trixie Minimal, architecture `armv7l` |
| Visage | NanoHat OLED, écran SSD1306 sur I²C0 et boutons K1, K2, K3 |
| Audio | Micro USB et enceinte amplifiée sur jack 3,5 mm, ou périphériques ALSA compatibles |
| Réseau | Ethernet pour l’installation, dongle Wi-Fi Linux compatible point d’accès `nl80211` |
| Autres | Alimentation stable, microSD de 16 Go ou plus, téléphone avec navigateur |

Télécharge l’image correspondant au [NanoPi NEO H3](https://armbian.com/boards/nanopineo) et suis le [guide de démarrage Armbian](https://docs.armbian.com/User-Guide_Getting-Started/). Branche le NanoHat hors tension. Connecte le réseau filaire, le micro et le dongle, puis alimente la carte. Termine l’initialisation Armbian depuis une console ou SSH.

### 2 · Installer le logiciel

Sur la carte, vérifie que `uname -m` indique `armv7l` et que `cat /etc/os-release` indique Debian 13. Le script contrôle aussi le modèle de carte. Il peut redémarrer le NanoPi pour activer le bus I²C et le codec analogique.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Le script installe les dépendances, crée l’environnement Python dans `/opt/manu/venv`, télécharge les modèles Vosk puis active [manu.service](manu.service). Après le démarrage, vérifie l’état avec `systemctl is-active manu`.

### 3 · Connecter depuis le téléphone

1. Avant de quitter Internet, prépare une [clé Gemini dans Google AI Studio](https://aistudio.google.com/apikey). Vérifie les quotas et conditions du modèle Live sur ton compte.
2. Si la radio ou un morceau YouTube est en cours, arrête la lecture avec K3. Appuie sur **K1**. Dès que le portail est prêt, un QR code remplace les yeux. Scanne-le avec l’appareil photo du téléphone, confirme la connexion à **MANU-SETUP** et reste connecté sans Internet. Si nécessaire, sélectionne ce réseau dans les réglages Wi-Fi. Si le réseau tarde, actualise la liste Wi-Fi. Une nouvelle pression sur K1 relance MANU-SETUP sur un autre canal.
3. Le NanoPi génère les deux QR codes hors ligne. Si le téléphone affiche la liste des réseaux, choisis **MANU-SETUP**. Une fois connecté, ouvre la notification du portail ou scanne le second QR code. À défaut, saisis **[http://192.168.77.1](http://192.168.77.1)** dans ton navigateur.
4. Renseigne ton Wi-Fi. Ouvre **Conversation**, ajoute la clé puis sélectionne **Enregistrer les réglages**.
5. Appuie sur **K2**. Le QR code disparaît et les yeux reviennent. MANU rejoint ton Wi-Fi. Teste « Quelle heure est-il ? ».

> [!WARNING]
> Le portail de proximité est ouvert par défaut, sans mot de passe ni code. Une personne à portée peut consulter les historiques et modifier la configuration. Utilise-le dans un lieu privé et ferme-le avec K2 dès que tu as terminé. Ne publie jamais tes clés, tes sauvegardes ou tes fichiers de configuration.

<a id="voix"></a>
## Une voix à ton rythme

Dans **K1 → Voix et volume**, commence par le langage et le caractère. Le curseur **Vitesse de parole** suit directement tes choix. Déplace-le ensuite de **70 à 140 %** par pas de 1 %. Enregistre avant de passer à une autre combinaison.

| Exemple en français | Intonation | Caractère | Vitesse proposée¹ |
|---|---|---|---:|
| Banlieue / verlan | Expressive | Pote chambreur | 109 % |
| Pédagogique | Posée | Professeur patient | 78 % |
| Sportif | Dynamique | Commentateur sportif | 122 % |

¹ Avec intensité « Très marqué », hauteur « Grave » et rythme « Variable et naturel ». La langue, le registre, l’intensité, la hauteur, le rythme, l’intonation et le caractère forment ensemble une combinaison. Si tu règles la première à 95 %, les deux autres conservent leur vitesse. Retrouve les mêmes sept choix pour retrouver tes 95 %.

**100 %** conserve la durée de la voix générée. [Le moteur audio](manu/tempo.py) utilise libsonic pour changer la durée en préservant la hauteur. Il traite les réponses, les annonces et les salutations. La radio et les signaux d’alarme gardent leur vitesse. Les pauses et la diction générées par Gemini varient d’une réponse à l’autre.

### Changer de langue en parlant

> **Toi** · Parle en arabe.<br>
> **Toi** · Maintenant, parle en arabe marocain.<br>
> **Toi** · Comment vas-tu aujourd’hui ?<br>
> **Toi** · Reviens au français.

Le changement vaut pour la discussion en cours. Pour fixer la langue de départ, choisis **Langue de réponse** dans K1. Tu peux demander une variété hors menu. Le modèle peut manquer de vocabulaire ou de précision régionale. « Traduis ce mot en anglais » vise une seule traduction. Le style **Franco-arabe** garde une base française.

- **Tu poses tes questions en français** · Garde Profils vocaux. MANU transcrit en français et peut répondre dans la langue demandée.
- **Tu veux aussi parler dans une autre langue** · Dans Conversation, choisis Audio direct, enregistre puis presse K2. Le flux micro est envoyé à Gemini et l’identification locale des interlocuteurs est suspendue pendant cet échange.

### Les réglages avancés

- **Personnalité** · 24 registres, 22 intonations et 23 caractères. Ajuste aussi humour, sarcasme, chaleur, énergie, curiosité, initiative, empathie, formalité et esprit joueur.
- **Personnes** · Dans **K1 → Conversation → Nouvelle personne**, saisis un prénom, enregistre puis appuie sur **K2**. La personne donne son accord à voix haute et répète les trois phrases proposées en français. Dans **Profils vocaux**, chaque demande est transcrite localement en français et le texte part vers Gemini. Une voix incertaine reste en invité. Les souvenirs privés sont séparés du fil collectif. Dis « Crée-moi un profil » ou « Apprends ma voix ». MANU vérifie d’abord si ta voix est connue. Si le prénom existe déjà, ouvre **Profils**, sélectionne-le et coche **Enregistrer la voix au prochain K2**. Enregistre, puis appuie sur **K2** pour réapprendre ta voix sans créer de doublon.
- **Conversation** · Dans **Nom de l’assistant**, remplace Manu par **Léo** et enregistre. Vérifie les phrases de réveil et d’arrêt affichées puis appuie sur K2. Par défaut, dis « Wesh Léo » ou « Léo » pour le réveiller et « Stop Léo » ou « Léo stop » pour l’arrêter. Les phrases personnalisées remplacent les variantes correspondantes. Les **Instructions personnalisées pour tous** priment sur le personnage et les consignes individuelles.
- **Audio et matériel** · Teste le micro et l’enceinte, ajuste gain, seuil de bruit et volumes. L’enceinte jack doit être amplifiée. Un câble USB peut uniquement servir à l’alimenter.
- **Visage** · Prévisualise les yeux, règle forme, expressivité, clignements et luminosité.
- **Musique** · Configure stations et fichiers locaux. La recherche par nom, langue, genre et pays dépend de Radio Browser et de la disponibilité des flux.
- **Heure et réveils** · Vérifie fuseau, horloge, date, répétitions et actions. Compose jusqu’à 12 étapes avec annonces, météo, informations, musique, pauses et arrêt. Contrôle chaque programmation après confirmation.
- **Diagnostic** · Inspecte les périphériques, le réseau, le stockage et l’état du service. Les clés multiples peuvent prendre le relais en cas d’erreur. Les quotas partagés restent applicables.

## Ce qui fonctionne en local

| Sur le NanoPi | Avec Internet |
|---|---|
| Regard OLED, boutons et portail K1 | Conversation et voix Gemini Live |
| Détection du réveil, commandes reconnues localement | Recherche, actualités et météo |
| Horloge, déclenchement des alarmes et signal sonore | Annonces générées au déclenchement |
| Lecture de fichiers présents sur la carte | Recherche et écoute de radios et de titres sur YouTube |

Les recherches publiques intégrées n’exigent pas de clé supplémentaire. Les services interrogés reçoivent les termes utiles de la requête. La couverture, les dates et la disponibilité varient. Demande une source et vérifie les informations importantes. Garde une alarme indépendante pour les échéances critiques.

<a id="aide"></a>
## Dépannage

| Symptôme | Premier contrôle |
|---|---|
| Pas de portail | Arrête la lecture avec K3, presse K1, rejoins MANU-SETUP et ouvre l’adresse HTTP du volet 02. |
| Aucun réveil vocal | Essaie K3, teste le micro USB puis vérifie la phrase de réveil et le gain. |
| Voix non reconnue | En mode **Profils vocaux**, dis une phrase complète après le réveil. Rouvre **K1 → Conversation** pour lire le résultat de la dernière vérification. Si la voix reste en mode invité, réessaie seul au calme ou choisis **Voir ou réapprendre les voix**. |
| Titre YouTube indisponible | Vérifie la connexion Internet, précise le titre et l’artiste ou essaie une autre version du morceau. |
| Réponse coupée | Éloigne le micro de l’enceinte. Diminue le gain si le retour acoustique déclenche une interruption. |
| Premier mot absent | Vérifie la mise en veille de l’enceinte. MANU insère environ 908 ms de silence à l’ouverture du jack. |
| Vitesse inattendue | Vérifie le profil actif et les sept choix de la combinaison. Sur la carte, contrôle `dpkg -s libsonic0`. |
| Écran noir | Vérifie le service, puis le montage hors tension. Contrôle le bus avec `i2cdetect -y 0`. |
| Pas de conversation en ligne | Vérifie le Wi-Fi, la date système, la clé et la disponibilité du modèle Live. |

<details>
<summary><b>Commandes de diagnostic sur la carte</b></summary>

```bash
systemctl is-enabled manu
systemctl status manu --no-pager
sudo journalctl -u manu -b -n 50 --no-pager
arecord -l
aplay -l
nmcli device status
timedatectl
```

Relis et masque les données privées avant de partager un journal. Le service redémarre automatiquement après un échec. [Le contrôle au démarrage](scripts/bootcheck.py) vérifie la copie installée avant le lancement.

</details>

## Mettre à jour et contribuer

Depuis le dossier cloné sur la carte, avec une connexion Ethernet disponible, lance `git pull --ff-only` puis `sudo bash install.sh`. Le script sauvegarde les réglages existants dans `/var/backups/manu` quand `settings.json` existe. Les modèles et fichiers musicaux sont exclus de cette sauvegarde. Garde une copie privée de tes médias.

| Chemin | Rôle |
|---|---|
| [main.py](manu/main.py) · [local.py](manu/local.py) | Démarrage, boutons et reconnaissance locale |
| [live.py](manu/live.py) · [tempo.py](manu/tempo.py) | Conversation, interruption et traitement du flux audio |
| [languages.py](manu/languages.py) · [styles.py](manu/styles.py) · [personality.py](manu/personality.py) | Consignes vocales, styles et héritage des préférences |
| [home.html](manu/home.html) · [portal.py](manu/portal.py) | Portail mobile et réglages avancés |
| [internet.py](manu/internet.py) · [radio.py](manu/radio.py) | Recherche et médias |
| [alarms.py](manu/alarms.py) · [scenarios.py](manu/scenarios.py) | Planification et enchaînement des actions |
| `/var/lib/manu` | Données privées, modèles et musique de l’installation |

Pour tester sous Linux, installe `libsonic0`, puis exécute les contrôles suivants depuis la racine du dépôt.

```bash
bash -n install.sh
python3 -m compileall -q manu
python3 -m unittest discover -v
```

La [suite de tests](.github/workflows/tests.yml) couvre notamment la mémorisation du débit, la durée et la hauteur d’un signal traité. Les essais physiques du micro, du jack et de l’écran complètent ces contrôles.

---

**MANU** · Projet de [s00r1](https://github.com/s00r1) · [Licence MIT](LICENSE) · [Historique des changements](CHANGELOG.md)

La licence du dépôt couvre le code et la documentation du projet. Les dépendances, les modèles téléchargés, les services externes et les flux radio conservent leurs propres conditions.

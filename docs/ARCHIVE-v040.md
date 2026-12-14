# Installation rapide sur NanoPi NEO (H3) / NEO2 (H5)

OS conseillé : **Armbian Debian 13 Trixie Minimal (CLI)**, image correspondant exactement à la carte : [NEO](https://armbian.com/boards/nanopineo) ou [NEO2](https://armbian.com/boards/nanopineo2). Flasher une microSD (16 Go minimum conseillé), démarrer avec Ethernet pour l'installation et terminer la configuration initiale Armbian. Préférer 512 Mo ou plus ; les performances de Vosk sur 512 Mo restent à mesurer.

Depuis le dossier des sources, une seule commande : `sudo bash install.sh`. Le script installe les dépendances, Vosk et ses modèles, active I2C0 en préservant les overlays existants, charge i2c-dev, désactive les services OLED connus en conflit, active NetworkManager, sélectionne le dongle détecté, et installe/active manu.service. Si I2C0 n'est pas encore présent, le NanoPi redémarre automatiquement (option `sudo MANU_NO_REBOOT=1 bash install.sh` pour reporter). Aucun installateur NanoHat constructeur supplémentaire n'est requis. MANU pilote directement SSD1306 et K1/K2/K3 par libgpiod avec repli sysfs. Les broches sont celles du fabricant : 0/2/3, actives à l'état haut. Les périphériques réels restent à tester.

Au premier démarrage, MANU ouvre le hotspot MANU-SETUP. Le mot de passe est affiché sur l'OLED. Sur le téléphone, ouvrir le portail proposé ou http://192.168.77.1. Renseigner Wi-Fi et clé Gemini, puis K2. K1 revient au portail, K3 coupe/rétablit le micro. Ne pas installer via SSH utilisant le dongle destiné au hotspot : sa connexion sera coupée.

# MANU v0.2.2 — assistant vocal français sur NanoPi

Prototype intégré, évolution de la v0.1.0. Une application Python, un fournisseur IA (Gemini Live), plusieurs clés facultatives et des composants locaux gratuits : Vosk pour les commandes et les empreintes vocales, SQLite pour les souvenirs, mpv pour la musique et luma.oled pour le visage. Aucun abonnement à un autre fournisseur nécessaire.

## Matériel et prérequis

- NanoPi NEO/NEO2 sous Debian ou Armbian récent, Python 3.9+, I2C, GPIO sysfs et NetworkManager. La compatibilité des wheels Vosk avec l'architecture ARM et le système doit être vérifiée par l'installateur. Les petits modèles français et speaker pèsent environ 54 Mo compressés ; la RAM en fonctionnement est supérieure et reste à mesurer, surtout sur 256/512 Mo.
- NanoHat OLED 128×64 ; bus I2C, GPIO et polarité ajustables. Les valeurs par défaut sont des hypothèses basées sur le NEO : I2C 0, adresse 0x3c, SSD1306, GPIO 0/2/3. Le daemon OLED d'origine doit être arrêté pour éviter les conflits.
- Dongle Wi-Fi compatible mode AP et nl80211, micro USB et haut-parleur ALSA, alimentation suffisante.
- Clé Gemini API et accès au modèle `gemini-3.8-live` ou un modèle Live compatible. Vérifier dans Google AI Studio l'accès et les quotas effectifs ; aucun quota ou tarif n'est garanti par MANU. Google Search est optionnel et peut avoir des coûts.

## Installation / mise à jour

Utiliser de préférence une carte SD dédiée et une liaison Ethernet ou une console pour SSH. L'installation ajoute NetworkManager et des composants réseau ; K1 déconnecte le dongle. Ne pas installer sans précaution sur un serveur existant.

```sh
unzip MANU-v0.2.2.zip
cd manu-v0.2.2
sudo bash install.sh
# arrêter le daemon OLED constructeur si actif ; vérifier les périphériques :
i2cdetect -l
arecord -l
aplay -l
ip link
sudo systemctl restart manu
sudo journalctl -u manu -f
```

L'installateur télécharge les modèles Vosk français et biométrique depuis leur site officiel et vérifie l'intégrité ZIP. Il préserve `/var/lib/manu` (configuration, clés, conversations, musique) lors des mises à jour. Il active le service au démarrage mais ne le lance pas immédiatement. Après configuration, le service tente de se connecter au Wi-Fi et attend le mot de réveil au démarrage.

## Commandes et configuration

- **K1** : réseau privé WPA2 `MANU-SETUP`, code affiché sur OLED. Connecter le téléphone, ouvrir le portail captif s'il est proposé. Sinon ouvrir `http://192.168.77.1`. Saisir le même code pour accéder aux réglages. Le portail HTTP ne dépend pas d'Internet, mais Android peut refuser l'ouverture automatique.
- **K2** : ferme le hotspot, rejoint le Wi-Fi configuré, lance l'écoute locale. Configure les clés, modèle, réseau, voix, style, ton, débit, seuil de reconnaissance, temps de veille, volume et recherche Google depuis le portail. Les voix et intonations sont des choix et instructions au modèle ; la précision acoustique n'est pas garantie. Les changements OLED/GPIO prennent effet au redémarrage du service.
- **K3** : désactive/réactive l'envoi audio et l'analyse locale. Ce n'est pas une coupure physique du micro. Après réactivation, dire la phrase de réveil. Pas d'arrêt électrique K3 dans cette version.
- **Réveil** : « wesh wesh » (modifiable), ou « salut Manu ». Vosk doit détecter la phrase ; le vocabulaire français peut mal reconnaître « wesh ». Pour une identification fiable, prononcer une phrase plus longue contenant « salut Manu » (ex. « Salut Manu, comment vas-tu aujourd'hui ? »).
- **Veille** : « ta gueule wesh » (modifiable), « Manu dors » ou délai d'inactivité (60 s par défaut). Le flux Gemini est fermé ; le traitement du réveil reste local. La phrase de réveil elle-même n'est pas envoyée à Gemini, parler après ouverture des yeux.
- **Voix** : demi-duplex par défaut (évite que MANU se réécoute). Activer le mode simultané dans le portail pour tester le barge-in avec un micro/haut-parleur équipé d'une annulation d'écho. L'annulation d'écho logicielle n'est pas intégrée ; l'interruption audio n'est pas garantie instantanée.
- **Visage** : regards, clignements, sommeil, écoute, réflexion, parole, musique et expressions simples estimées à partir des mots de la réponse. Le rendu ne prétend pas interpréter finement toutes les émotions.

Si les boutons ne fonctionnent pas, utiliser ces commandes par Ethernet/console :

```sh
sudo systemctl kill --kill-whom=main -s SIGUSR1 manu # K1
sudo systemctl kill --kill-whom=main -s SIGUSR2 manu # K2
sudo systemctl kill --kill-whom=main -s SIGALRM manu # K3
```

## Personnes et mémoire

1. Dans K1, créer un profil (nom ou pseudo), enregistrer, ouvrir ses réglages.
2. Après consentement de la personne, cocher l'autorisation et « Enregistrer la voix au prochain K2 » ; enregistrer les réglages, puis K2.
3. La personne prononce trois phrases différentes d'environ cinq secondes, avec une pause entre chacune. OLED affiche la progression. Les empreintes numériques sont sauvegardées localement, pas les enregistrements bruts.
4. À chaque réveil, MANU compare les empreintes et sélectionne le profil si le score est suffisant et non ambigu. Sinon, mode invité. Pour changer de personne, mettre MANU en veille puis le réveiller. Pas de reconnaissance automatique fiable de plusieurs voix simultanées ; la biométrie n'est pas une authentification, un enregistrement ou une erreur peut tromper le système. Ne pas stocker de données sensibles sur la seule foi de la voix. Informer les personnes de l'envoi audio au cloud pendant les conversations.

Les transcriptions sont stockées dans SQLite par profil. Les 30 derniers messages (limite 12 000 caractères) et les préférences sont rechargés dans chaque session, y compris au changement de clé. Les phrases explicites « je préfère », « j'aime », « retiens que », etc., sont mémorisées automatiquement. L'historique complet est exportable par profil depuis K1, mais il n'y a pas de recherche sémantique globale ni de résumé intelligent exhaustif. On peut effacer les conversations, modifier les préférences, retirer le consentement, effacer les empreintes ou supprimer le profil. Par défaut, les invités n'ont pas de mémoire persistante ; l'option d'enregistrement des invités crée un historique invité commun et ne doit être activée qu'avec leur accord.

## Musique

Déposer les fichiers audio dans `/var/lib/manu/music` (MP3, FLAC, OGG, WAV, M4A, OPUS), ou ajouter des URL directes de radios légitimes dans le portail (une par ligne, `Nom | https://...`). Par exemple :

- « Lance la musique »
- « Joue la radio Jazz » (si la radio Jazz est configurée)
- « Joue [nom exact du fichier sans extension] »
- « Arrête la musique »

Le lecteur mpv prend le relais et la session IA se ferme pour économiser les quotas. Le réveil local arrête la musique et réouvre la discussion. La reconnaissance pendant une musique forte dépend du matériel. Pas de catalogue Spotify/Deezer/YouTube, ni de recherche de musique arbitraire en streaming dans cette version.

## Clés et web

Plusieurs clés Gemini peuvent être configurées pour les projets et usages autorisés. Déduplication, refroidissement 5 min sur quota, exclusion des clés refusées jusqu'au redémarrage du mode IA, reconnexion sur nouvelle clé et rechargement du contexte du profil. Une phrase en cours peut être interrompue ; aucun flux audio perdu n'est rejoué. Si toutes les clés sont indisponibles, MANU repasse en veille et l'utilisateur peut le réveiller plus tard. Les limites sont par projet, pas par clé ; respecter les conditions Google, ne pas multiplier les comptes pour contourner les limites. La recherche Web Google est activable dans le portail, selon les capacités du modèle et la tarification du projet.

Les clés, empreintes et identifiants Wi-Fi sont stockés localement dans un répertoire root 0700, en clair et non chiffrés. Le portail est protégé par le code WPA2 et un cookie de session, accessible pendant K1 uniquement. Ne pas exposer le portail sur Internet. Ne jamais publier le répertoire de données sur GitHub.

## Tests et état réel

```sh
python3 -m unittest -v test_manu
python3 -m compileall -q manu
bash -n install.sh
python3 -m manu.main --demo --data ./demo-data
# http://127.0.0.1:8080, code dans le terminal
```

Les tests incluent le changement de clé avec conservation du contexte (simulé), les commandes de réveil, le calcul de similarité de voix (vecteurs synthétiques), la mémoire et le portail HTTP local, et le routage des commandes musicales (lecteur simulé). Ils ne valident pas la latence, le fonctionnement réel des modèles Vosk, le matériel, le portail Android ou l'accès Gemini réel. L'installation des dépendances sur ARM n'a pas été exécutée dans le conteneur de développement. Une procédure de CI est fournie pour un dépôt GitHub ultérieur.

Sources : https://alphacephei.com/vosk/models ; https://ai.google.dev/gemini-api/docs/live-api ; https://ai.google.dev/gemini-api/docs/live-api/tools ; https://github.com/friendlyarm/NanoHatOLED

## Réglages audio depuis K1 (v0.2.2)

La rubrique Audio liste les périphériques ALSA détectés. Branche le micro et le haut-parleur, puis recharge la page. Sélectionne les deux périphériques, règle le gain numérique micro (0–200 %), le seuil anti-bruit simple (0–20 %, 0 = désactivé), le volume de la voix et le volume de la musique indépendamment. Le bouton Tester le haut-parleur émet un signal ; le bouton Tester le micro enregistre trois secondes, indique le niveau de crête et rejoue l'échantillon. Rien n'est conservé ni transmis à Gemini pendant ce test. Les réglages de test s'appliquent immédiatement sans être sauvegardés ; Enregistrer les rend permanents, K2 lance MANU.

Le choix de la voix Gemini propose 30 noms prédéfinis ; débit et tonalité sont des consignes au modèle et non une garantie de modification acoustique exacte. Chaque profil peut hériter de ces réglages ou les personnaliser. Le mode conversation simultanée exige une bonne annulation d'écho matérielle ou système : le seuil anti-bruit n'est pas une annulation d'écho. L'écoute locale de la phrase de réveil nécessite Vosk et un micro compatible. Les tests matériels restent à réaliser sur NanoPi.

## v0.4.0 — socle fiabilité et ergonomie

Cette version conserve les scénarios, les réveils, la mémoire individuelle et le fonctionnement K1/K2/K3. Nouveautés :

- **Mémoire long terme** : index SQLite FTS5 (repli par mots-clés sur les 20 000 derniers messages si FTS5 absent), recherche accent-insensible via `manu_memory` ; faits durables séparés, consultables et supprimables dans K1. L'IA peut rechercher une ancienne conversation au lieu de ne recevoir que les 30 derniers échanges. Ce n'est pas encore une recherche vectorielle/semantique exhaustive. Les profils invités ne sont pas mémorisés sauf consentement configuré. Supprimer un souvenir structuré ne supprime pas automatiquement les transcriptions historiques ; effacer également l'historique pour cela.
- **Dialogue** : la demande prononcée dans la phrase de réveil est conservée et transmise au modèle ; lecture de secours française locale si le modèle fournit une transcription mais aucun audio ; délais maximum pour le micro et le lecteur ; outil de médias unique pour éviter la double exécution locale/cloud. Le lancement demandé à Gemini s'effectue après la réponse vocale, avec annonce locale en cas d'échec. Pas d'annulation d'écho logicielle intégrée.
- **Reconnexions** : réponses d'outils mises en cache durant une conversation (y compris changement de clé), dédoublonnage des créations d'alarmes identiques sur 15 secondes ; classification des erreurs d'accès, quota, configuration et réseau. Ce mécanisme n'est pas une garantie d'exécution exactement une fois après une coupure électrique. La reprise conserve les transcriptions disponibles mais ne restitue pas les paquets audio perdus.
- **Routines** : jours de répétition sélectionnables (lundi à dimanche), en plus des réveils ponctuels et quotidiens ; éditeur visuel de 12 actions dans K1, réorganisation et exemple météo → infos → RTL2. Les scénarios interrompus par redémarrage restent signalés comme interrompus plutôt que rejoués automatiquement. Une longue routine peut retarder une autre alarme : pas encore de gestion de priorité audio préemptive.
- **Diagnostic K1** : version, architecture, périphériques ALSA, état OLED, I²C/GPIO, modèles, Wi-Fi, NTP, espace libre et état des clés sans afficher leur valeur. Limitation des tentatives de connexion au portail. Récupération d'un JSON de configuration illisible en conservant une copie locale.
- **Installation/mise à jour** : sauvegarde privée de la configuration et de la base dans `/var/backups/manu` avant mise à jour, sans recopier les modèles ni la musique ; activation OLED et vérification des modules comme auparavant. Les sauvegardes peuvent contenir des secrets, les conserver hors de GitHub. Mise à jour depuis une copie propre du dépôt ou ZIP versionné.
- **Animation** : respiration subtile en veille, écoute plus expressive, conservation des premiers échantillons de l'enveloppe audio en cas de réponse longue. L'OLED reste limité par sa fréquence de rafraîchissement et le bus I²C.

### Validation

```bash
python3 -m compileall -q manu
bash -n install.sh
python3 -m unittest discover -v
```

La suite comporte 33 tests unitaires et d'intégration locale simulée. La syntaxe du JavaScript généré par le portail a été contrôlée avec `node --check` lorsque Node est disponible. Cela ne valide pas l'installateur exécuté sur ARM, l'acoustique physique, les GPIO, l'AP Wi-Fi, les quotas ou l'API Gemini réelle. La v0.4.0 reste une version de développement. Les modèles et tarifs Gemini doivent être vérifiés dans AI Studio pour chaque projet ; les clés multiples ne doivent pas servir à contourner les limites d'un fournisseur.

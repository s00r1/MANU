# Installation rapide sur NanoPi NEO (H3) / NEO2 (H5)

OS conseillé : **Armbian Debian 13 Trixie Minimal (CLI)**, image correspondant exactement à la carte : [NEO](https://armbian.com/boards/nanopineo) ou [NEO2](https://armbian.com/boards/nanopineo2). Flasher une microSD (16 Go minimum conseillé), démarrer avec Ethernet pour l'installation et terminer la configuration initiale Armbian. Préférer 512 Mo ou plus ; les performances de Vosk sur 512 Mo restent à mesurer.

Depuis le dossier des sources, une seule commande : `sudo bash install.sh`. Le script installe les dépendances, Vosk et ses modèles, active I2C0 en préservant les overlays existants, charge i2c-dev, désactive les services OLED connus en conflit, active NetworkManager, sélectionne le dongle détecté, et installe/active manu.service. Si I2C0 n'est pas encore présent, le NanoPi redémarre automatiquement (option `sudo MANU_NO_REBOOT=1 bash install.sh` pour reporter). Aucun installateur NanoHat constructeur supplémentaire n'est requis. MANU pilote directement SSD1306 et K1/K2/K3 par libgpiod avec repli sysfs. Les broches sont celles du fabricant : 0/2/3, actives à l'état haut. Les périphériques réels restent à tester.

Au premier démarrage, MANU ouvre le hotspot MANU-SETUP. Le mot de passe est affiché sur l'OLED. Sur le téléphone, ouvrir le portail proposé ou http://192.168.77.1. Renseigner Wi-Fi et clé Gemini, puis K2. K1 revient au portail, K3 coupe/rétablit le micro. Ne pas installer via SSH utilisant le dongle destiné au hotspot : sa connexion sera coupée.

# MANU v0.3.1 — assistant vocal français sur NanoPi

Prototype intégré, évolution de la v0.1.0. Une application Python, un fournisseur IA (Gemini Live), plusieurs clés facultatives et des composants locaux gratuits : Vosk pour les commandes et les empreintes vocales, SQLite pour les souvenirs, mpv pour la musique et luma.oled pour le visage. Aucun abonnement à un autre fournisseur nécessaire.

## Matériel et prérequis

- NanoPi NEO/NEO2 sous Debian ou Armbian récent, Python 3.11+, I2C, GPIO sysfs et NetworkManager. La compatibilité des wheels Vosk avec l'architecture ARM et le système doit être vérifiée par l'installateur. Les petits modèles français et speaker pèsent environ 54 Mo compressés ; la RAM en fonctionnement est supérieure et reste à mesurer, surtout sur 256/512 Mo.
- NanoHat OLED 128×64 ; bus I2C, GPIO et polarité ajustables. Les valeurs par défaut sont des hypothèses basées sur le NEO : I2C 0, adresse 0x3c, SSD1306, GPIO 0/2/3. Le daemon OLED d'origine doit être arrêté pour éviter les conflits.
- Dongle Wi-Fi compatible mode AP et nl80211, micro USB et haut-parleur ALSA, alimentation suffisante.
- Clé Gemini API et accès au modèle `gemini-3.8-live` ou un modèle Live compatible. Vérifier dans Google AI Studio l'accès et les quotas effectifs ; aucun quota ou tarif n'est garanti par MANU. Google Search est optionnel et peut avoir des coûts.

## Installation / mise à jour

Utiliser de préférence une carte SD dédiée et une liaison Ethernet ou une console pour SSH. L'installation ajoute NetworkManager et des composants réseau ; K1 déconnecte le dongle. Ne pas installer sans précaution sur un serveur existant.

```sh
unzip MANU-v0.3.1.zip
cd manu-v0.3.1
sudo bash install.sh
# arrêter le daemon OLED constructeur si actif ; vérifier les périphériques :
i2cdetect -l
arecord -l
aplay -l
ip link
sudo systemctl restart manu
sudo journalctl -u manu -f
```

L'installateur télécharge les modèles Vosk français et biométrique depuis leur site officiel et vérifie l'intégrité ZIP. Il préserve `/var/lib/manu` (configuration, clés, conversations, musique) lors des mises à jour. Il active le service au démarrage et le redémarre immédiatement si I²C0 est déjà disponible, sinon un redémarrage système est proposé automatiquement. Après configuration, le service tente de se connecter au Wi-Fi et attend le mot de réveil au démarrage.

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

Les tests incluent le changement de clé avec conservation du contexte (simulé), les commandes de réveil, le calcul de similarité de voix (vecteurs synthétiques), la mémoire et le portail HTTP local, et le routage des commandes musicales (lecteur simulé). Ils ne valident pas la latence, le fonctionnement réel des modèles Vosk, le matériel, le portail Android ou l'accès Gemini réel. L'installation des dépendances sur ARM n'a pas été exécutée dans le conteneur de développement. Une procédure de CI est incluse pour GitHub Actions.

Sources : https://alphacephei.com/vosk/models ; https://ai.google.dev/gemini-api/docs/live-api ; https://ai.google.dev/gemini-api/docs/live-api/tools ; https://github.com/friendlyarm/NanoHatOLED

## Réglages audio depuis K1 (v0.2.2)

La rubrique Audio liste les périphériques ALSA détectés. Branche le micro et le haut-parleur, puis recharge la page. Sélectionne les deux périphériques, règle le gain numérique micro (0–200 %), le seuil anti-bruit simple (0–20 %, 0 = désactivé), le volume de la voix et le volume de la musique indépendamment. Le bouton Tester le haut-parleur émet un signal ; le bouton Tester le micro enregistre trois secondes, indique le niveau de crête et rejoue l'échantillon. Rien n'est conservé ni transmis à Gemini pendant ce test. Les réglages de test s'appliquent immédiatement sans être sauvegardés ; Enregistrer les rend permanents, K2 lance MANU.

Le choix de la voix Gemini propose 30 noms prédéfinis ; débit et tonalité sont des consignes au modèle et non une garantie de modification acoustique exacte. Chaque profil peut hériter de ces réglages ou les personnaliser. Le mode conversation simultanée exige une bonne annulation d'écho matérielle ou système : le seuil anti-bruit n'est pas une annulation d'écho. L'écoute locale de la phrase de réveil nécessite Vosk et un micro compatible. Les tests matériels restent à réaliser sur NanoPi.


## Réveils, scénarios, alertes et minuteurs (v0.3.1)

MANU planifie localement une date/heure ou un délai relatif, avec répétition quotidienne facultative. Les actions restent dans SQLite après redémarrage, sans laisser une session Gemini ouverte. Les alarmes en retard de plus de 12 h sont notées manquées (ou reprogrammées le lendemain si quotidiennes). Une séquence interrompue en cours par un redémarrage n'est pas rejouée automatiquement ; son statut est conservé. Un NanoPi sans horloge RTC fiable a besoin de NTP après coupure de courant ou d'une mise à l'heure manuelle. Le robot doit être alimenté.

Exemples vocaux (après réveil ou préfixe « Manu ») :

- « Dans 1h15 tu me fais une alerte en me disant la météo et les infos puis en mettant la radio RTL2. »
- « Dans 2h30 fais une alerte en me racontant des conneries. »
- « Réveille-moi demain à 7 heures avec la musique. »
- « Tous les jours à 7h30, donne-moi les infos sportives puis joue dix minutes de musique. » (interprétation via Gemini).
- « Minuteur de 10 minutes », « Quelle heure est-il ? », « Arrête le réveil », « Encore 5 minutes ».

Les formulations simples sont reconnues localement ; les formulations complexes nécessitent Gemini Live. Le modèle demande à l'ordonnanceur de sauvegarder une liste d'actions validées, plutôt que d'attendre en ligne. Les actions autorisées sont : sonnerie, parole exacte, blague, météo (ville), infos (thème), annonce IA personnalisée, lecture d'un fichier audio ou d'une radio configurée, arrêt musique, pause. Limites : 12 actions par scénario, 1 h par durée de pause/musique, 2 h de durées cumulées. Aucune commande système arbitraire. Une radio sans durée reste en lecture à la fin ; si une annonce suit, elle coupe la musique avant de parler. La musique dépend des sources disponibles et du réseau. RTL2 est préconfigurée à la première installation (URL directe publiée par Flux Radios ; flux réel non testé). Pour les installations existantes, ajouter `RTL2 | http://streaming.radio.rtl2.fr/rtl2-1-44-128` à la liste si nécessaire.

Depuis K1, régler la ville météo, l'heure/date, le fuseau, le volume, et programmer une alarme avec date/heure OU délai en minutes. Une action par ligne dans le champ scénario. Exemple :

```text
météo
infos | France et monde
radio | RTL2
```

Les scénarios et résultats d'exécution apparaissent dans le portail. Pour les annonces météo/infos, activer la recherche Google et renseigner la ville. Les réponses sont demandées au déclenchement avec les clés Gemini configurées ; si la recherche est désactivée, sans source retournée par Gemini ou indisponible, MANU annonce que les données ne sont pas vérifiées, puis continue les autres actions. Google Search et Gemini peuvent être soumis à des quotas et frais. En cas de panne, les phrases et blagues ont une synthèse vocale locale eSpeak NG (moins naturelle). Une musique stockée sur la carte SD peut être lue hors connexion. K3 interrompt une alarme ou une séquence en cours ; pendant une annonce programmée, l'écoute micro est suspendue pour éviter l'écho.

Le visage est animé avec des transitions lissées, clignements naturels, regards, sourire, clin d'œil et niveau d'énergie tiré du PCM de la voix. Réglages et test OLED dans K1. Le rendu pendant la musique est une animation de danse, pas une analyse du rythme réel. Les tests de simulation (23 tests) ne valident pas encore la carte ARM, les GPIO, le dongle, l'OLED, Gemini Live, le flux RTL2 ni la qualité sonore en conditions réelles.

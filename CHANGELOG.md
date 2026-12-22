# Historique de MANU

## [v1.0.4](docs/RELEASE-v1.0.4.md) · YouTube et profils vocaux

- Recherche d’un morceau sur YouTube, diffusion audio avec `yt-dlp` et `mpv`, gestion des échecs et commandes K1 / K2 / K3.
- Prise en compte du nouveau nom et des phrases personnalisées au réveil, à l’arrêt et pendant la musique. Priorité aux instructions communes actualisées.
- Comparaison de plusieurs échantillons de voix, diagnostic dans Conversation et protection des profils en cas de doute.
- Demande de profil en invité reconnue dans des formulations plus naturelles. Relais de Gemini vers le dialogue local avec consentement, reprise sous le bon prénom et protection contre les doublons.
- Onze README et onze guides A4 actualisés. Sources multilingues et contrôles d’impression disponibles dans [scripts/guides](scripts/guides/BUILD.md).

## [v1.0.3](docs/RELEASE-v1.0.3.md) · Point d’accès K1

- Contrôle du mode AP, du SSID, du canal, du DNS et de la redirection HTTP avant affichage du QR.
- Surveillance pendant la configuration et nouvelle tentative sur un autre canal en cas de panne. K1 relance le réseau, K2 ferme le portail.
- Procédure de reconnexion ajoutée aux onze guides et README. Test de déclenchement vocal rendu déterministe.

## [v1.0.2](docs/RELEASE-v1.0.2.md) · Lecture continue et commandes vocales

- Lecture en continu avec une file bornée sur le H3. La fin de génération déclenche le vidage de libsonic et du lecteur ALSA. Un accusé de fin tardif ne doit plus interrompre la demande suivante.
- Suppression du plafond de 1 200 caractères pour le relais vocal et des limites fixes de 18, 60 et 65 secondes dans les chemins de lecture concernés. Les délais de sécurité portent sur les blocages.
- Commande « réponds » facultative en fin de demande, protection des emplois ordinaires du verbe, nettoyage des marques parasites dans le contexte sans modifier les historiques sauvegardés.
- Vérification des hypothèses de reconnaissance vocale pendant la lecture. Le bouton K3 garde la priorité.
- Onze modes d’emploi illustrés réorganisés par usage et onze README actualisés.

## [v1.0.1](docs/RELEASE-v1.0.1.md) · Écoute et configuration Wi-Fi

- Navigation entre onze README et onze guides A4 fournis dans la release.
- Génération locale du QR Wi-Fi, puis du QR d’accès au portail quand un téléphone rejoint le réseau.

- Détection de voix et filtrage des bruits courts pour éviter une écoute sans fin après la question.
- Détection complémentaire de « réponds » à la fin de la demande.
- QR code Wi-Fi sur le NanoHat quand le portail K1 est prêt. Retour aux yeux avec K2. Le smartphone peut demander une confirmation.
- Pour mettre à jour une carte, relancer l’installation afin d’ajouter la dépendance Python qrcode.

## [v1.0.0](docs/RELEASE-v1.0.0.md) · Première version stable

- [Mode d’emploi à télécharger](https://github.com/s00r1/MANU/releases/download/v1.0.0/MANU-Mode-emploi-v1.0.0.pdf) et archive accompagnée de sommes de contrôle.
- Arrêt vocal dans les deux ordres par défaut. Les longues phrases peuvent dépasser 30 secondes et les sourcils attendent la fin de la transcription locale.
- Correction des réveils datés, des jours de semaine, des fractions d’heure et du contenu des rappels.
- Protection contre certaines créations intempestives de minuteurs et contre les réponses locales erronées aux questions d’heure étrangère.
- Transmission des questions de suivi à Gemini après une commande locale, lorsque la conversation en ligne est disponible.
- Récupération des réglages partiellement endommagés et validation de la phrase de réveil.

## v0.10.0 · Débit de parole et langues

- Le curseur K1 règle la vitesse de 70 à 140 %. Les sept paramètres de parole déterminent la valeur initiale. Chaque combinaison mémorise son propre réglage.
- Le traitement libsonic s’applique au flux Gemini, aux annonces et aux salutations. Il laisse les stations et les signaux sonores à leur vitesse d’origine.
- Le menu propose 51 langues et variantes. La conversation accepte aussi des demandes hors menu selon les capacités du modèle. La langue demandée pendant une discussion peut remplacer temporairement celle du profil.
- Le [guide imprimable](docs/MODE%20D%27EMPLOIS.pdf) réunit 16 volets sur quatre feuilles A4 avec QR code et adresse du projet.
- L’installateur ajoute le paquet Debian `libsonic0`. Pour mettre à jour une carte existante, suis la section de mise à jour du [README](README.md).

## v0.9.1 à v0.9.8 · Vie quotidienne

- Choix de registres, personnages, intonations et intensités. Exemples et réglages depuis le téléphone.
- Démarrage silencieux du jack, réduction du retour acoustique et commande d’arrêt configurable.
- Recherche publique, radios mondiales avec propositions de remplacement, volume séparé et touches de lecture.
- Pupilles animées, indicateurs de conversation et reprise de l’affichage au démarrage.

## Archives techniques

[0.9.0](docs/RELEASE-v0.9.0.md) · [0.8.0](docs/RELEASE-v0.8.0.md) · [0.7.0](docs/RELEASE-v0.7.0.md) · [0.6.0](docs/RELEASE-v0.6.0.md)

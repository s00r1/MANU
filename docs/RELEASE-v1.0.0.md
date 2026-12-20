# MANU 1.0.0 · NanoPi NEO H3 et NanoHat OLED

**[Télécharger le mode d’emploi utilisateur (PDF)](https://github.com/s00r1/MANU/releases/download/v1.0.0/MANU-Mode-emploi-v1.0.0.pdf)** · [Installation](https://github.com/s00r1/MANU/tree/v1.0.0#installation)

Imprime les quatre feuilles A4 en portrait, recto simple et à taille réelle. Les deux pointillés délimitent les quatre volets de chaque feuille. Le dernier volet contient le QR code du projet et son adresse.

### Dans cette version

- Conversation vocale Gemini Live, réveil local, profils, regard animé et arrêt par K3 ou les deux formulations « Stop Manu » et « Manu stop ».
- Écoute adaptative pour les longues prises de parole. Les segments de transcription sont regroupés avant la réponse.
- Débit réglable de 70 à 140 %, mémorisé par combinaison de réglages vocaux. Changement de langue ou de dialecte en conversation, selon les capacités du modèle.
- Radios mondiales, commandes de volume distinctes, recherches en ligne et scénarios programmés.
- Corrections du calcul des dates, des fractions d’heure et des libellés de rappels. Les demandes ambiguës ne doivent plus être assimilées à la prochaine occurrence d’une heure.
- Meilleure prise en charge des demandes de suivi après une commande locale et des rubriques de configuration endommagées.

### Installer ou mettre à jour

Extrais **MANU-v1.0.0.zip** sur la carte sous Armbian Debian 13 Minimal, ouvre le dossier extrait et lance `sudo bash install.sh`. Utilise Ethernet pendant l’installation. Le script peut redémarrer la carte. Pour une mise à jour, sauvegarde tes données privées et tes fichiers musicaux au préalable.

La conversation en ligne nécessite une clé Gemini compatible. Les commandes locales restent en français. Le réseau de configuration MANU-SETUP est ouvert par défaut. Ferme-le avec K2 après usage.

Le fichier **SHA256SUMS.txt** permet de vérifier les deux téléchargements avec `sha256sum -c SHA256SUMS.txt`.

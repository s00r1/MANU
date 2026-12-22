# MANU 1.0.4

**YouTube, profils vocaux et personnalisation** · Pour NanoPi NEO v1 H3 avec NanoHat OLED sous Armbian Debian 13 Minimal.

[**MANU · ZIP**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-v1.0.4.zip) · [**11 guides · ZIP**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guides-v1.0.4.zip)

| Langue / Language | README | Guide · A4 |
|---|---|---|
| Français | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.md) | [PDF · FR](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-FR-v1.0.4.pdf) |
| العربية | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.ar.md) | [PDF · AR](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-AR-v1.0.4.pdf) |
| English | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.en.md) | [PDF · EN](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-EN-v1.0.4.pdf) |
| Deutsch | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.de.md) | [PDF · DE](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-DE-v1.0.4.pdf) |
| 简体中文 | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.zh.md) | [PDF · ZH](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-ZH-v1.0.4.pdf) |
| Español | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.es.md) | [PDF · ES](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-ES-v1.0.4.pdf) |
| Italiano | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.it.md) | [PDF · IT](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-IT-v1.0.4.pdf) |
| Português | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.pt.md) | [PDF · PT](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-PT-v1.0.4.pdf) |
| 한국어 | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.ko.md) | [PDF · KO](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-KO-v1.0.4.pdf) |
| Türkçe | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.tr.md) | [PDF · TR](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-TR-v1.0.4.pdf) |
| Русский | [README](https://github.com/s00r1/MANU/blob/v1.0.4/README.ru.md) | [PDF · RU](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-RU-v1.0.4.pdf) |

### Écouter un morceau

Dis « Wesh Manu », attends le point d’écoute puis essaie **« Fais-moi écouter Papaoutai de Stromae sur YouTube »**. MANU cherche une vidéo publique et diffuse le son d’un seul titre. Le titre et l’artiste aident à choisir la bonne version. Internet est nécessaire. Certains titres peuvent être indisponibles.

| Pendant la lecture | K1 | K2 | K3 |
|---|---|---|---|
| Radio ou YouTube | Baisser de 10 points | Monter de 10 points | Arrêter |

Pour revenir aux réglages, arrête la musique avec K3 puis appuie sur K1. « Baisse ta voix » règle les réponses de l’assistant.

### Faire reconnaître sa voix

- Dans **K1 → Conversation**, choisis **Profils vocaux**, enregistre puis appuie sur K2. Après le réveil, dis **« Crée-moi un profil pour que tu me reconnaisses »** ou **« Apprends ma voix »**. La carte vérifie d’abord si la voix est connue. Pour un nouveau profil, elle demande un prénom, l’accord oral et des phrases à répéter.
- MANU peut désormais lancer cette procédure locale même en invité. Gemini ne peut ni donner l’accord à ta place ni choisir une voix à remplacer. Une fois la voix reconnue, MANU reprend la conversation sous le profil vérifié.
- **Déjà inscrit ?** Pose une question de quelques secondes au calme, puis regarde le dernier résultat dans **K1 → Conversation**. En cas de doute, MANU reste en invité et garde les souvenirs privés séparés. Pour recommencer, ouvre **Profils**, sélectionne le prénom et coche **Enregistrer la voix au prochain K2**. Enregistre puis appuie sur K2. La reconnaissance vocale peut se tromper.

### Personnaliser MANU

Dans **Conversation**, change le nom et vérifie les phrases de réveil et d’arrêt affichées avant de quitter par K2. Avec « Léo », essaie « Wesh Léo » et « Stop Léo ». Les phrases personnalisées remplacent les variantes correspondantes. Les consignes communes priment sur les styles et compléments individuels. L’ancien contexte ne doit plus réintroduire des consignes remplacées.

### Installer la mise à jour

1. Télécharge et décompresse le ZIP de MANU ou mets à jour ta copie du dépôt. Sur la carte, ouvre le dossier contenant `install.sh`.
2. Lance `sudo bash install.sh`. Le script sauvegarde les réglages existants sous `/var/backups/manu` et installe notamment `yt-dlp` et `mpv`. Une modification matérielle peut nécessiter un redémarrage.
3. Vérifie le retour des yeux et dis ta phrase de réveil. Utilise K3 pour commencer sans le réveil vocal.

**Impression** · Chaque guide comprend quatre feuilles A4 portrait. Imprime au recto à 100 %, une page PDF par feuille. Les pointillés séparent déjà les quatre volets à plier. Le volet 16 contient le QR code et l’adresse du projet.

**Téléchargements** · [Empreintes SHA-256](https://github.com/s00r1/MANU/releases/download/v1.0.4/SHA256SUMS.txt) · [Changements depuis la v1.0.3](https://github.com/s00r1/MANU/compare/v1.0.3...v1.0.4)

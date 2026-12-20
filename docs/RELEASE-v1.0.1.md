# MANU 1.0.1

[**MANU · ZIP**](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-v1.0.1.zip) · [**11 guides · ZIP**](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guides-v1.0.1.zip)

| Langue / Language | README | Guide · A4 |
|---|---|---|
| Français | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.md) | [PDF · FR](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-FR-v1.0.1.pdf) |
| العربية | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.ar.md) | [PDF · AR](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-AR-v1.0.1.pdf) |
| English | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.en.md) | [PDF · EN](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-EN-v1.0.1.pdf) |
| Deutsch | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.de.md) | [PDF · DE](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-DE-v1.0.1.pdf) |
| 简体中文 | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.zh.md) | [PDF · ZH](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-ZH-v1.0.1.pdf) |
| Español | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.es.md) | [PDF · ES](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-ES-v1.0.1.pdf) |
| Italiano | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.it.md) | [PDF · IT](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-IT-v1.0.1.pdf) |
| Português | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.pt.md) | [PDF · PT](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-PT-v1.0.1.pdf) |
| 한국어 | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.ko.md) | [PDF · KO](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-KO-v1.0.1.pdf) |
| Türkçe | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.tr.md) | [PDF · TR](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-TR-v1.0.1.pdf) |
| Русский | [README](https://github.com/s00r1/MANU/blob/v1.0.1/README.ru.md) | [PDF · RU](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-RU-v1.0.1.pdf) |

### Configuration par téléphone

Hors radio, appuie sur **K1** et scanne le QR code Wi-Fi. Si le téléphone affiche la liste des réseaux, sélectionne **MANU-SETUP**. Accepte de rester connecté sans Internet. Le portail peut s’ouvrir directement ou via une notification. Une fois le téléphone connecté, le second QR code ouvre http://192.168.77.1. Les deux codes sont générés sur le NanoPi sans Internet. **K2** ferme le réseau et réaffiche les yeux immédiatement.

### Conversation et documentation

- Détection de fin de parole adaptée au bruit ambiant et reconnaissance complémentaire de « réponds ».
- Onze README avec navigation entre les langues. Les libellés de l’interface et les commandes locales restent en français. Choisis **Audio direct** pour poser des questions dans une autre langue.
- Guides imprimables en quatre feuilles A4, recto simple, à 100 %. Plie chaque feuille sur les deux pointillés.

### Mise à jour

Sur le NanoPi NEO H3 sous Armbian Debian 13 Minimal, sauvegarde tes données, extrais l’archive MANU et lance `sudo bash install.sh` pour installer aussi la dépendance QR. Ferme le portail ouvert avec K2 après usage. Les sommes de contrôle des treize fichiers sont dans `SHA256SUMS.txt`.

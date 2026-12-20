# MANU 1.0.2

[**MANU · ZIP**](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-v1.0.2.zip) · [**11 guides · ZIP**](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guides-v1.0.2.zip)

| Langue / Language | README | Guide · A4 |
|---|---|---|
| Français | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.md) | [PDF · FR](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-FR-v1.0.2.pdf) |
| العربية | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.ar.md) | [PDF · AR](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-AR-v1.0.2.pdf) |
| English | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.en.md) | [PDF · EN](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-EN-v1.0.2.pdf) |
| Deutsch | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.de.md) | [PDF · DE](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-DE-v1.0.2.pdf) |
| 简体中文 | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.zh.md) | [PDF · ZH](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-ZH-v1.0.2.pdf) |
| Español | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.es.md) | [PDF · ES](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-ES-v1.0.2.pdf) |
| Italiano | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.it.md) | [PDF · IT](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-IT-v1.0.2.pdf) |
| Português | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.pt.md) | [PDF · PT](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-PT-v1.0.2.pdf) |
| 한국어 | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.ko.md) | [PDF · KO](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-KO-v1.0.2.pdf) |
| Türkçe | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.tr.md) | [PDF · TR](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-TR-v1.0.2.pdf) |
| Русский | [README](https://github.com/s00r1/MANU/blob/v1.0.2/README.ru.md) | [PDF · RU](https://github.com/s00r1/MANU/releases/download/v1.0.2/MANU-Guide-RU-v1.0.2.pdf) |

### Une conversation plus fluide

- Pose ta question et fais une pause. Pour avancer la réponse, termine ta demande par « réponds ». Cette commande est facultative. Les instructions et le contexte transmis au modèle ont été corrigés pour éviter qu’il la répète.
- Pour demander une longue lecture, dis par exemple « Lis ce passage en entier, jusqu’au dernier mot ». MANU laisse la sortie audio terminer ce qu’elle a reçu. Les annonces et le relais vocal des réponses textuelles bénéficient aussi de la lecture en continu.
- Pendant la lecture, le détecteur local vérifie davantage les hypothèses provisoires pour éviter de prendre la voix de MANU pour « Stop Manu ». Tu peux toujours appuyer sur **K3** pour l’arrêter immédiatement.
- Une coupure réseau ou une réponse incomplète du modèle peut encore interrompre le contenu à la source. Pour reprendre, indique le dernier passage entendu. MANU ne répète pas automatiquement une demande déjà en cours de lecture.

### Bien démarrer

Les onze guides suivent le même parcours en quatre feuilles. La première explique le branchement, le Wi-Fi et les boutons. Les suivantes regroupent la voix et les langues, les usages quotidiens, puis les réglages et le dépannage. Imprime en **A4 portrait, recto simple, à 100 %**, puis plie sur les pointillés. Le dernier volet contient le QR du dépôt et son adresse.

### Mise à jour

Sur NanoPi NEO H3 sous Armbian Debian 13 Minimal, sauvegarde tes données, extrais l’archive MANU et lance `sudo bash install.sh` dans le dossier extrait. Si tu utilises un clone Git, lance d’abord `git pull --ff-only`. Les empreintes des treize fichiers sont dans `SHA256SUMS.txt`.

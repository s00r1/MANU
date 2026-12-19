# MANU v0.9.0 · Conversation et reprise de parole

Version de développement pour le NanoPi NEO H3 sous Armbian Debian 13.

- Le micro reste ouvert pendant la transcription et la réponse en mode Profils vocaux. Une file bornée sépare la capture et la reconnaissance. La pause de fin varie de 800 à 1 400 ms. Le mot facultatif « réponds » peut la réduire à 200 ms.
- La reprise de parole ferme la réponse en cours, coupe la sortie audio et conserve jusqu’à 600 ms du début de la nouvelle demande. Une nouvelle session Gemini reprend la conversation sans répéter la salutation.
- Le filtre utilise le son envoyé au lecteur, SpeexDSP et le détecteur vocal WebRTC. Le bruit, une voix en arrière-plan ou un haut-parleur très proche peuvent perturber la détection. K3 termine la conversation.
- Les annonces utilisent Gemini avec la voix configurée. Les accueils Puck enregistrés et les sonneries restent disponibles localement. Un texte à lire, y compris un libellé de rappel, est transmis à Gemini. Les réponses vocales dynamiques nécessitent une connexion.
- Les yeux se recentrent pendant l’écoute et les mouvements verticaux sont progressifs. Le rythme de rafraîchissement tient compte du temps de transfert I²C.
- L’identification conserve ses seuils. Un réveil anonyme sans prise de parole ne suffit plus à déclarer une discussion collective.

## Validation

Lancer `python -m unittest discover -v`. Sur carte, vérifier le réveil, une question ordinaire, une hésitation, une interruption pendant la lecture, puis K3. Les délais de silence ne comprennent ni la transcription locale ni le réseau. La reconnaissance locale reste coûteuse sur H3.

Pour une mise à niveau manuelle, installer les paquets Debian `libspeexdsp1` et `libwebrtc-audio-processing-1-3` avant le redémarrage du service. L’installation complète les inclut.

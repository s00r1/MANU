[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

# MANU 1.0.1 · Bedienungsanleitung

MANU ist ein Sprachassistent mit animierten Augen für NanoPi NEO v1 H3 und NanoHat OLED. Vosk erkennt französische Befehle lokal. Online-Gespräche laufen über Gemini Live.

[**Herunterladen · PDF**](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-DE-v1.0.1.pdf)　·　[ZIP](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-v1.0.1.zip)　·　[GitHub Releases](https://github.com/s00r1/MANU/releases/tag/v1.0.1)

Drucke vier A4-Blätter einseitig im Hochformat bei 100 %. Falte jedes Blatt entlang beider gepunkteter Linien.

## Installation und Updates

Verwende Armbian Debian 13 Minimal (armv7l), Ethernet und eine microSD-Karte ab 16 GB. Führe die Befehle auf dem Board aus. Es kann dabei neu starten.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Sichere vor Updates Daten und Musik. Führe im Projektordner git pull --ff-only aus und wiederhole den letzten Befehl. Prüfe Dienst und Audiogeräte. Teile keine privaten Protokolle.

```bash
systemctl is-active manu
systemctl is-enabled manu
arecord -l
aplay -l
sudo journalctl -u manu -b -n 50 --no-pager
```

## 01 · Erste Schritte

1. Setze das NanoHat bei ausgeschaltetem Gerät auf. Schließe USB-Mikrofon und WLAN-Adapter mit Access-Point-Modus an. Verbinde den Aktivlautsprecher mit der Klinkenbuchse.
2. Schalte das Board ein. Sobald die Augen erscheinen, folge beim ersten Mal Abschnitt 02. Später verbindet sich MANU selbst.
3. Sage „Wesh Manu“ oder drücke K3. Warte auf den pulsierenden Punkt, stelle deine Frage und mache eine Pause.

## 02 · WLAN einrichten

1. Besorge unter aistudio.google.com/apikey einen passenden Gemini-Schlüssel. Stoppe das Radio und drücke K1.
2. Scanne den QR-Code oder wähle MANU-SETUP. Bleibe auch ohne Internet verbunden. Scanne bei Bedarf den neuen QR-Code oder rufe http://192.168.77.1 auf.
3. Trage WLAN-Name und Passwort ein. Füge unter Conversation den Schlüssel hinzu. Speichere und drücke K2. Die Augen erscheinen sofort wieder.

## 03 · Die drei Tasten

1. K1 öffnet die Einstellungen. Bei laufendem Radio sinkt die Lautstärke um zehn Punkte.
2. K2 beendet die Einrichtung und aktiviert das Zuhören. Beim Radio steigt die Lautstärke um zehn Punkte.
3. K3 startet im Ruhezustand ein Gespräch oder beendet die Ausgabe, das Nachdenken, das Radio oder einen Alarm. Die Einrichtung beendest du mit K2.

## 04 · Die Augen verstehen

1. Ein pulsierender Punkt zeigt, dass MANU zuhört. Mache am Satzende eine Pause. Mit „réponds“ forderst du die Antwort sofort an.
2. Die Augenbrauen zeigen an, dass MANU nachdenkt. Die Balken folgen der Stimme. Drücke K3, falls MANU dich überhört.
3. „Stop Manu“ und „Manu stop“ beenden das Gespräch. Ein eigener Stoppbefehl unter Conversation ersetzt beide.

## 05 · Stimme wählen

1. Wähle unter K1 → Voix et volume eine Gemini-Stimme und die Antwortsprache. Beachte das Beispiel unter dem Stilmenü.
2. Banlieue / verlan nutzt französischen Slang. Franco-arabe mischt Französisch mit arabischen Ausdrücken. Wähle Intensität, Charakter und Betonung.
3. Unter Rythme et façon de parler findest du Tonhöhe, Rhythmus und Antwortlänge. Humor und Sarkasmus stehen in den erweiterten Einstellungen. Speichere und drücke K2.

## 06 · Sprechtempo

1. Sprache, Sprachstil, Intensität, Charakter, Betonung, Tonhöhe und Rhythmus bestimmen den Vorschlag.
2. Stelle Vitesse de parole auf 70 bis 140 %. Bei 100 % bleibt das Originaltempo erhalten. Probiere 90 % für Erklärungen.
3. Speichere vor jedem Stilwechsel. MANU merkt sich das Tempo jeder Kombination. Persönliche Einstellungen haben Vorrang. Das Radio bleibt unverändert.

## 07 · Stimmprofile

1. Wähle unter Conversation die Option Profils vocaux. Starte mit Zustimmung der Person unter Personnes das Training in ruhiger Umgebung.
2. Bei Unsicherheit verwendet MANU das Gastprofil. Schalte Musik aus und sprich allein. Wiederhole das Training bei Bedarf.
3. Lege Stimme und Vorlieben pro Profil fest. Verwalte Verlauf und Erinnerungen in den erweiterten Einstellungen. Sprecht in Gruppen nacheinander.

## 08 · Ton und Anzeige

1. Wähle unter Audio et matériel das USB-Mikrofon und die Klinken- oder USB-Ausgabe. Beginne leise. Der Mikrofontest spielt eine kurze Aufnahme ab.
2. Vergrößere den Abstand zum Lautsprecher. Senke die Verstärkung bei Selbstunterbrechungen. Erhöhe sie langsam bei zu leisem Eingang.
3. Stimme, Wecker und Radio haben eigene Lautstärken. Unter Visage kannst du Augenform, Helligkeit, Blinzeln und Ausdruck anpassen.

## 09 · Wecker und Termine

1. Prüfe unter Heure et réveils die Zeitzone. „Mets un minuteur de huit minutes“ stellt einen Timer für acht Minuten.
2. Probiere im direkten Audiomodus „Erinnere mich am 20. Dezember 2027 um 11:25 Uhr an die Akte.“ Prüfe Datum, Text und Wiederholung.
3. K3 stoppt den Alarm. „Encore cinq minutes“ verschiebt ihn. Lass das Gerät eingeschaltet. Nutze für wichtige Termine einen zweiten Wecker.

## 10 · Radio und Musik

1. Suche nach Sender, Stil, Land oder Sprache. Probiere „Mets une radio de jazz au Japon“. Unter Musique verwaltest du Favoriten und lokale Dateien.
2. Wähle bei Störungen eine Alternative. Sage „Wesh Manu“, warte, bis es leiser wird, und sage „coupe la radio“. Oder drücke K3.
3. „Baisse ta voix“ senkt die Stimme von MANU. „Baisse le son“ senkt die aktive Quelle. Beim Radio helfen K1 und K2.

## 11 · Im Internet suchen

1. Nenne Ort und Zeitraum. Frage im direkten Audiomodus „Regnet es am Samstag in Nantes?“ oder frage nach deinem Verein.
2. Lass dir Quelle und Datum nennen. Ergebnisse können veraltet oder falsch sein.
3. Probiere „Sag mir morgen um acht das Wetter und die Nachrichten und starte dann RTL2.“ Prüfe den Termin. Die Daten werden erst dann abgerufen.

## 12 · Fehler beheben

1. Keine Antwort? Teste K3 und die Audiogeräte. Prüfe unter Diagnostic WLAN, Schlüssel und Kontingent. Bei neuem WLAN hilft Abschnitt 02.
2. Dunkles Display? Prüfe die Stromversorgung. Trenne den Strom, bevor du das NanoHat neu aufsetzt. Lass Dienst und I²C-Bus prüfen.
3. MANU-SETUP ist standardmäßig offen. Personen in der Nähe können Einstellungen und Verlauf aufrufen. Schließe es mit K2. Vermeide vertrauliche Angaben.

## 13 · Sprache wechseln

1. Sage „Parle en allemand“ für Deutsch oder „Reviens au français“ für Französisch. Unter Langue de réponse legst du die Startsprache fest.
2. Bitte um britisches Englisch oder marokkanisches Arabisch. Wie gut ein Dialekt gelingt, hängt von Gemini ab.
3. Eine einzelne Übersetzung wie „Übersetze Guten Abend ins Italienische“ ändert die Gesprächssprache nicht dauerhaft.

## 14 · Deutsch sprechen

1. Profils vocaux erkennt Stimmen und schreibt französische Sprache lokal als Text auf. Gemini erhält den Text und kann auf Deutsch antworten.
2. Wähle zum Deutschsprechen K1 → Conversation → Reconnaissance → Audio direct. Speichere und drücke K2. Audio geht an Gemini. Die lokale Sprechererkennung pausiert.
3. Lokale Befehle bleiben französisch. Versuche bei Problemen Hochdeutsch. Mit K3 kannst du jederzeit unterbrechen.

## 15 · Ablauf planen

1. Wähle unter Heure et réveils Uhrzeit, Wochentage, Wiederholung und Lautstärke.
2. Kombiniere bis zu zwölf Schritte wie Signalton, Ansage, Wetter, Pause, Witz, Nachrichten, Frage, Musik oder Wiedergabestopp.
3. Teste einen Termin in zwei Minuten. Prüfe die Lautstärke. Online-Ansagen brauchen Internet und einen gültigen Schlüssel. K3 stoppt den Alarm.

## 16 · Projekt und Hilfe

1. Drücke K2 und scanne den Code oder gib die Adresse ein. Dort findest du das Projekt und Updates.
2. Nenne bei Fragen die Version und gedrückten Tasten. Entferne Schlüssel, Passwörter und private Gespräche.

[https://github.com/s00r1/MANU](https://github.com/s00r1/MANU)

[MIT](LICENSE) · [CHANGELOG](CHANGELOG.md)

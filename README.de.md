[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

![MANU · Ein Blick, eine Stimme, drei Tasten](docs/manu.svg)

<p align="center">
  <a href="https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-DE-v1.0.4.pdf"><b>Anleitung herunterladen · A4-PDF</b></a>　·　
  <a href="#installation">Installation</a>　·　
  <a href="#voix">Stimme und Tempo</a>　·　
  <a href="#aide">Fehlerbehebung</a>　·　
  <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <img alt="Version 1.0.4" src="https://img.shields.io/badge/MANU-1.0.4-006D67">
  <img alt="Allwinner-H3-Prozessor" src="https://img.shields.io/badge/ARMv7-H3-163751">
  <a href="https://github.com/s00r1/MANU/actions/workflows/tests.yml"><img alt="Python-Tests" src="https://github.com/s00r1/MANU/actions/workflows/tests.yml/badge.svg"></a>
</p>

### MANU 1.0.4 · Name des Assistenten, Stimmprofile und YouTube

[**Anleitung herunterladen (PDF)**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-DE-v1.0.4.pdf) · [Online lesen](docs/guides/MANU-Guide-DE-v1.0.4.pdf) · [MANU herunterladen (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-v1.0.4.zip) · [Alle Anleitungen (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guides-v1.0.4.zip) · [Version 1.0.4](https://github.com/s00r1/MANU/releases/tag/v1.0.4)

Unter **K1 → Conversation** kannst du MANU umbenennen, gemeinsame Anweisungen mit Vorrang festlegen und nachsehen, wen MANU bei der letzten Anfrage erkannt hat. Um ein Lied auf YouTube abzuspielen, nenne Titel und Interpret.

**„Wesh Manu, sag mir morgen um acht, wie das Wetter in Nantes wird, und schalte dann das Radio ein.“**

MANU ist ein französischsprachiger Sprachassistent für den **NanoPi NEO v1 H3**. Das NanoHat OLED verleiht ihm ausdrucksstarke Augen. Beim Zuhören pulsiert ein Punkt, beim Nachdenken heben sich die Brauen und beim Sprechen bewegt sich eine Wellenform im Takt der Stimme. Nach der Einrichtung kann das Handy in der Tasche bleiben.

Vosk erkennt Aktivierungswörter und lokale Befehle auf dem Gerät. Für Onlinegespräche und Sprachausgabe über Gemini Live brauchst du Internet und einen passenden API-Schlüssel.

> **MANU schon eingerichtet?** Schau dir [die drei Tasten](#boutons) an. Du verschenkst MANU? Drucke die [Kurzanleitung](docs/guides/MANU-Guide-DE-v1.0.4.pdf) einseitig im A4-Hochformat bei 100 % aus. Falte jedes Blatt ohne Schneiden an beiden gestrichelten Linien. Feld 16 enthält den QR-Code und die vollständige Adresse des Repositorys. Lies die 16 Felder auf den aufgefalteten Blättern von links nach rechts.

<a id="boutons"></a>
## Die drei Tasten

| Taste | Im Alltag | Bei Radio- oder YouTube-Wiedergabe |
|:---:|---|---|
| **K1** | Gespräch beenden und Einstellungen öffnen | Lautstärke −10 Punkte |
| **K2** | Einstellungen schließen, WLAN wieder verbinden und zuhören | Lautstärke +10 Punkte |
| **K3** | Im Standby ein Gespräch starten, sonst Gespräch oder Alarm beenden | Wiedergabe stoppen |

**Zum Sprechen** sag „Wesh Manu“ oder drücke K3. Warte auf den pulsierenden Punkt. Eine natürliche Pause reicht. Bei Bedarf schließe mit „réponds“ ab. Zum Beenden sag **„Stop Manu“** oder **„Manu stop“**. Eine eigene Stoppformel unter K1 ersetzt beide. Nach einer kurzen Antwort wartet MANU etwa eine Sekunde, bei unvollständigen Sätzen bis zu 2,2 Sekunden. Audio direct nutzt [Geminis Erkennung des Sprechendes](https://aistudio.google.com/docs/live-api/capabilities). Bei Lärm oder Echo wirkt K3 direkt am Gerät.

> Sage für eine vollständige Lesung „Lies den ganzen Text bis zum letzten Wort vor.“ Lass MANU ausreden oder unterbrich mit K3. Das optionale „réponds“ gehört ans Ende deiner Frage. Nenne nach einem Verbindungsabbruch die letzte gehörte Stelle.

### Zum Ausprobieren

| Thema | Frag MANU … |
|---|---|
| Gespräch | „Erklär mir die Gezeiten, als wäre ich zehn.“ |
| Persönliches Gedächtnis | „Merk dir, dass FIP mein Lieblingssender ist.“ |
| Timer | „Stell einen Timer auf acht Minuten.“ |
| Erinnerung mit Datum | „Erinnere mich am 20. Dezember 2027 um 11:25 Uhr daran, die Besuchsakte weiterzubearbeiten.“ |
| Wecker | „Weck mich morgen um sieben.“ Dann „Noch fünf Minuten.“ |
| Suche | „Such die neuesten Nachrichten zum FC Nantes. Wann erschienen die Artikel?“ |
| Wetter | „Regnet es am Sonntagvormittag in Marseille?“ |
| Internetradio | „Spiel französischen Rap im Radio“ oder „Such Jazz aus Japan.“ |
| Stimme | „Sprich leiser.“ „Sprich Englisch.“ „Wechsle in den französisch-arabischen Modus.“ |
| Augen | „Zwinker mir zu.“ |

Sag beim Radiohören „Wesh Manu“, warte, bis es leiser wird, und gib innerhalb von sieben Sekunden den Befehl. „Baisse le son“ senkt die Lautstärke der aktiven Quelle, „Baisse ta voix“ die der Antworten. Fällt ein Stream aus, probiere einen vorgeschlagenen Sender oder ein anderes Genre.

**Um ein bestimmtes Lied auf YouTube zu hören**, sag auf Französisch „Fais-moi écouter Papaoutai de Stromae sur YouTube“. MANU spielt einen einzelnen Titel und kehrt danach in den Standby-Modus zurück. Mit K1 stellst du die Musik leiser, mit K2 lauter und mit K3 stoppst du die Wiedergabe. Falls die lokale Spracherkennung für Französisch den Titel falsch versteht, probiere den Modus **Audio direct** von Gemini aus.

Bei einer bestehenden Installation aktualisierst du zuerst den Quellcode und führst dann `sudo bash install.sh` erneut aus, um `yt-dlp` und `mpv` zu installieren. Für die Wiedergabe brauchst du eine Internetverbindung. MANU sendet die Suchbegriffe ohne Anmeldung mit einem persönlichen Konto an YouTube und streamt den Ton öffentlicher Videos, ohne das Lied dauerhaft zu speichern. Manche Videos sind nicht verfügbar.

<a id="installation"></a>
## Installation auf einer neuen Platine

### 1 · Hardware vorbereiten

| Komponente | Zielkonfiguration |
|---|---|
| Platine | FriendlyELEC NanoPi NEO der ersten Generation, Allwinner H3, ARM 32 Bit |
| System | Armbian Debian 13 Trixie Minimal, Architektur `armv7l` |
| Display | NanoHat OLED mit SSD1306 an I²C0 und den Tasten K1, K2, K3 |
| Audio | USB-Mikrofon und Aktivlautsprecher an der 3,5-mm-Buchse oder ALSA-kompatible Geräte |
| Netzwerk | Ethernet zur Installation und Linux-WLAN-Adapter mit `nl80211`-Hotspot-Unterstützung |
| Sonstiges | Stabiles Netzteil, microSD ab 16 GB, Handy mit Browser |

Lade das Image für den [NanoPi NEO H3](https://armbian.com/boards/nanopineo) herunter und folge der [Armbian-Anleitung](https://docs.armbian.com/User-Guide_Getting-Started/). Stecke das NanoHat bei getrennter Stromversorgung auf. Schließe Ethernet, Mikrofon und Adapter an und schalte dann das Gerät ein. Schließe die Einrichtung über Konsole oder SSH ab.

### 2 · Software installieren

Prüfe, ob `uname -m` den Wert `armv7l` und `cat /etc/os-release` Debian 13 anzeigt. Das Skript prüft auch das Platinenmodell. Zum Aktivieren von I²C und Analog-Codec kann es den NanoPi neu starten.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Das Skript installiert Abhängigkeiten, erstellt die Python-Umgebung in `/opt/manu/venv`, lädt Vosk-Modelle und aktiviert [manu.service](manu.service). Prüfe nach dem Start `systemctl is-active manu`.

### 3 · Mit dem Handy verbinden

1. Besorge dir vor dem Trennen der Internetverbindung einen [Gemini-Schlüssel in Google AI Studio](https://aistudio.google.com/apikey). Prüfe Kontingente und Bedingungen für das Live-Modell deines Kontos.
2. Falls gerade das Radio oder ein YouTube-Titel läuft, stoppe die Wiedergabe mit K3. Drücke **K1**. Sobald das Portal bereit ist, erscheint ein QR-Code anstelle der Augen. Scanne ihn, bestätige **MANU-SETUP** und bleibe auch ohne Internet verbunden. Du kannst das Netz auch in den WLAN-Einstellungen wählen. Falls das Netz noch fehlt, aktualisiere die WLAN-Liste. Drücke erneut K1, um MANU-SETUP auf einem anderen Kanal zu starten.
3. Der NanoPi erzeugt beide Codes offline. Erscheint eine Netzliste, wähle **MANU-SETUP**. Öffne nach der Verbindung die Portalbenachrichtigung oder scanne den zweiten QR-Code. Alternativ gib **[http://192.168.77.1](http://192.168.77.1)** im Browser ein.
4. Trage die WLAN-Daten ein. Öffne **Conversation**, füge den Schlüssel ein und wähle **Enregistrer les réglages**.
5. Drücke **K2**. Die Augen kehren zurück und MANU verbindet sich mit deinem WLAN. Probiere „Quelle heure est-il ?“.

> [!WARNING]
> Das lokale Portal ist standardmäßig ohne Passwort oder Code offen. Alle in Reichweite können den Verlauf lesen und Einstellungen ändern. Nutze es in privater Umgebung und schließe es mit K2. Veröffentliche niemals Schlüssel, Sicherungen oder Konfigurationsdateien.

<a id="voix"></a>
## Eine Stimme in deinem Tempo

Wähle unter **K1 → Voix et volume** zuerst Sprachstil und Charakter. **Vitesse de parole** passt sich an. Ändere das Tempo in Einerschritten von **70 bis 140 %**. Speichere vor dem Wechsel der Kombination.

| Französischer Sprachstil | Betonung | Charakter | Empfohlenes Tempo¹ |
|---|---|---|---:|
| Banlieue / verlan | Expressive | Pote chambreur | 109 % |
| Pédagogique | Posée | Professeur patient | 78 % |
| Sportif | Dynamique | Commentateur sportif | 122 % |

¹ Bei Intensität „Très marqué“, Tonhöhe „Grave“ und Rhythmus „Variable et naturel“. Sprache, Sprachstil, Intensität, Tonhöhe, Rhythmus, Betonung und Charakter bilden eine Kombination. Setzt du die erste auf 95 %, bleiben die anderen beiden unverändert. Dieselben sieben Einstellungen rufen wieder 95 % auf.

**100 %** entspricht der Originaldauer. [Die Audioverarbeitung](manu/tempo.py) ändert mit libsonic die Dauer bei gleicher Tonhöhe. Das gilt für Antworten, Ansagen und Begrüßungen. Radio und Wecktöne bleiben unverändert. Pausen und Aussprache von Gemini variieren.

### Sprache per Sprachbefehl wechseln

> **Du** · Sprich Arabisch.<br>
> **Du** · Sprich jetzt marokkanisches Arabisch.<br>
> **Du** · Wie geht es dir heute?<br>
> **Du** · Zurück zu Französisch.

Die Auswahl gilt für das laufende Gespräch. Die Startsprache legst du unter **Langue de réponse** in K1 fest. Auch Varietäten außerhalb des Menüs sind möglich. Wortschatz und regionale Genauigkeit variieren. „Übersetze dieses Wort ins Englische“ gilt einmalig. **Franco-arabe** behält Französisch als Grundlage.

- **Fragen auf Französisch** · Lass Profils vocaux aktiv. MANU transkribiert Französisch und antwortet in der gewählten Sprache.
- **Auch selbst anderssprachig sprechen** · Wähle unter Conversation die Option Audio direct, speichere und drücke K2. Das Mikrofonsignal geht an Gemini. Die lokale Sprechererkennung pausiert während des Gesprächs.

### Erweiterte Einstellungen

- **Personnalité** · 24 Sprachstile, 22 Betonungen und 23 Charaktere. Regle Humor, Sarkasmus, Herzlichkeit, Energie, Neugier, Eigeninitiative, Empathie, Förmlichkeit und Verspieltheit.
- **Personnes** · Gib unter **K1 → Conversation → Nouvelle personne** einen Vornamen ein, speichere und drücke **K2**. Die Person stimmt mündlich zu und wiederholt die drei französischen Sätze, die MANU vorspricht. **Profils vocaux** transkribiert jede Frage lokal auf Französisch und sendet den Text an Gemini. Bei Unsicherheit gilt der Gastmodus. Private Erinnerungen bleiben vom Gruppengespräch getrennt. Sage auf Französisch „Crée-moi un profil“ oder „Apprends ma voix“. MANU prüft zuerst, ob es deine Stimme kennt. Ist dein Name schon vorhanden, wähle ihn unter **Profils** aus und aktiviere **Enregistrer la voix au prochain K2**. Speichere und drücke **K2**, um deine Stimme ohne zweites Profil neu einzulernen.
- **Conversation** · Ändere **Nom de l’assistant** von Manu zu **Léo** und speichere. Prüfe die angezeigten Befehle zum Aktivieren und Stoppen und drücke dann K2. Standardmäßig weckst du den Assistenten mit „Wesh Léo“ oder „Léo“ und stoppst ihn mit „Stop Léo“ oder „Léo stop“. Eigene Befehle ersetzen die jeweiligen Varianten. Die Vorgaben unter **Instructions personnalisées pour tous** haben Vorrang vor Rollen und individuellen Anweisungen.
- **Audio et matériel** · Teste Mikrofon und Lautsprecher. Regle Verstärkung, Rauschschwelle und Lautstärken. Die Klinkenbuchse erfordert Aktivlautsprecher. USB dient eventuell nur zur Stromversorgung.
- **Visage** · Vorschau der Augen, Form, Ausdruck, Blinzeln und Helligkeit.
- **Musique** · Richte Sender und lokale Dateien ein. Die Suche nach Name, Sprache, Genre und Land hängt von Radio Browser und verfügbaren Streams ab.
- **Heure et réveils** · Prüfe Zeitzone, Uhrzeit, Datum, Wiederholungen und Aktionen. Kombiniere bis zu 12 Schritte mit Ansagen, Wetter, Nachrichten, Musik, Pausen und Stopp. Kontrolliere jeden bestätigten Zeitplan.
- **Diagnostic** · Prüfe Geräte, Netzwerk, Speicher und Dienststatus. Bei Fehlern können Ersatzschlüssel übernehmen. Gemeinsame Kontingente gelten weiter.

## Was lokal funktioniert

| Auf dem NanoPi | Mit Internet |
|---|---|
| OLED-Augen, Tasten und K1-Portal | Gespräch und Stimme über Gemini Live |
| Aktivierung und lokale Befehle | Suche, Nachrichten und Wetter |
| Uhr, Alarmauslösung und Wecktöne | Bei Auslösung erzeugte Ansagen |
| Dateien auf dem Gerät abspielen | Radiosender und YouTube-Titel suchen und streamen |

Integrierte öffentliche Suchen brauchen keinen weiteren Schlüssel. Anbieter erhalten die Suchbegriffe. Abdeckung, Aktualität und Verfügbarkeit variieren. Frage nach Quellen und prüfe wichtige Angaben. Nutze für wichtige Termine einen zweiten Wecker.

<a id="aide"></a>
## Fehlerbehebung

| Problem | Erster Schritt |
|---|---|
| Kein Portal | Wiedergabe mit K3 stoppen, K1 drücken, MANU-SETUP wählen und die HTTP-Adresse aus Feld 02 öffnen. |
| Keine Reaktion | K3 probieren, USB-Mikrofon testen, Aktivierungsformel und Verstärkung prüfen. |
| Stimme nicht erkannt | Sag im Modus **Profils vocaux** nach der Aktivierung einen ganzen Satz. Öffne **K1 → Conversation** erneut, um das letzte Prüfergebnis zu sehen. Bleibst du im Gastmodus, versuche es allein in ruhiger Umgebung oder wähle **Voir ou réapprendre les voix**. |
| YouTube-Titel nicht verfügbar | Prüfe die Internetverbindung, nenne Titel und Interpret oder versuche eine andere Version des Lieds. |
| Antwort bricht ab | Abstand zwischen Mikrofon und Lautsprecher vergrößern. Bei Echo Verstärkung senken. |
| Erstes Wort fehlt | Standby des Lautsprechers prüfen. MANU fügt beim Öffnen des Klinkenausgangs etwa 908 ms Stille ein. |
| Falsches Tempo | Profil und sieben Einstellungen prüfen. `dpkg -s libsonic0` auf dem Gerät ausführen. |
| Schwarzes Display | Dienst prüfen, vor der Montagekontrolle Strom trennen. Bus mit `i2cdetect -y 0` testen. |
| Kein Onlinegespräch | WLAN, Systemdatum, Schlüssel und Verfügbarkeit des Live-Modells prüfen. |

<details>
<summary><b>Diagnosebefehle auf dem Gerät</b></summary>

```bash
systemctl is-enabled manu
systemctl status manu --no-pager
sudo journalctl -u manu -b -n 50 --no-pager
arecord -l
aplay -l
nmcli device status
timedatectl
```

Prüfe Protokolle und entferne private Daten vor der Weitergabe. Der Dienst startet nach Fehlern automatisch neu. [Die Startprüfung](scripts/bootcheck.py) kontrolliert die installierte Kopie vor dem Start.

</details>

## Aktualisieren und mitwirken

Führe im geklonten Verzeichnis auf dem Gerät mit Ethernet `git pull --ff-only` und dann `sudo bash install.sh` aus. Falls `settings.json` existiert, sichert das Skript die Einstellungen in `/var/backups/manu`. Modelle und Musik sind ausgenommen. Sichere deine Medien separat.

| Pfad | Aufgabe |
|---|---|
| [main.py](manu/main.py) · [local.py](manu/local.py) | Start, Tasten und lokale Erkennung |
| [live.py](manu/live.py) · [tempo.py](manu/tempo.py) | Gespräch, Unterbrechungen und Audiostreaming |
| [languages.py](manu/languages.py) · [styles.py](manu/styles.py) · [personality.py](manu/personality.py) | Sprachanweisungen, Stile und Vererbung von Einstellungen |
| [home.html](manu/home.html) · [portal.py](manu/portal.py) | Mobiles Portal und erweiterte Einstellungen |
| [internet.py](manu/internet.py) · [radio.py](manu/radio.py) | Suche und Medien |
| [alarms.py](manu/alarms.py) · [scenarios.py](manu/scenarios.py) | Zeitpläne und Aktionsfolgen |
| `/var/lib/manu` | Private Daten, Modelle und Musik |

Installiere zum Testen unter Linux `libsonic0` und führe diese Prüfungen im Stammverzeichnis des Repositorys aus.

```bash
bash -n install.sh
python3 -m compileall -q manu
python3 -m unittest discover -v
```

[Die Tests](.github/workflows/tests.yml) prüfen unter anderem das gespeicherte Tempo sowie Dauer und Tonhöhe der Signale. Teste auch Mikrofon, Klinkenausgang und Display am Gerät.

---

**MANU** · Projekt von [s00r1](https://github.com/s00r1) · [MIT-Lizenz](LICENSE) · [Änderungsprotokoll](CHANGELOG.md)

Die Lizenz gilt für Projektcode und Dokumentation. Für Abhängigkeiten, heruntergeladene Modelle, externe Dienste und Radiostreams gelten eigene Bedingungen.

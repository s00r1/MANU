[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

![MANU · One look, one voice, three buttons](docs/manu.svg)

<p align="center">
  <a href="https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-EN-v1.0.4.pdf"><b>Download the user guide · A4 PDF</b></a>　·　
  <a href="#installation">Installation</a>　·　
  <a href="#voix">Voice and speed</a>　·　
  <a href="#aide">Troubleshooting</a>　·　
  <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <img alt="Version 1.0.4" src="https://img.shields.io/badge/MANU-1.0.4-006D67">
  <img alt="Allwinner H3 processor" src="https://img.shields.io/badge/ARMv7-H3-163751">
  <a href="https://github.com/s00r1/MANU/actions/workflows/tests.yml"><img alt="Python tests" src="https://github.com/s00r1/MANU/actions/workflows/tests.yml/badge.svg"></a>
</p>

### MANU 1.0.4 · Assistant name, voice profiles and YouTube

[**Download the user guide (PDF)**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-EN-v1.0.4.pdf) · [Read online](docs/guides/MANU-Guide-EN-v1.0.4.pdf) · [Download MANU (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-v1.0.4.zip) · [All guides (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guides-v1.0.4.zip) · [Release 1.0.4](https://github.com/s00r1/MANU/releases/tag/v1.0.4)

Under **K1 → Conversation**, you can rename MANU, set shared instructions that take priority and see who MANU recognised on the last request. To play a song on YouTube, ask for it by title and artist.

**“Wesh Manu, tomorrow at eight, give me the weather in Nantes and then turn on the radio.”**

MANU is a French-speaking voice companion for the **NanoPi NEO v1 H3**. The NanoHat OLED gives it expressive eyes. A dot pulses while it listens, eyebrows rise when it thinks and a waveform follows its voice. Once you set up the board, your phone can stay in your pocket.

Vosk handles wake phrases and local commands on the board. Online conversation and speech synthesis use Gemini Live and require internet access and a compatible key.

> **Already set up MANU?** Start with [the three buttons](#boutons). Giving MANU as a gift? Print the [pocket guide](docs/guides/MANU-Guide-EN-v1.0.4.pdf) single-sided on portrait A4 at 100%. Fold each sheet along both dotted lines without cutting. Panel 16 includes the repository QR code and full address. Read the 16 panels from left to right with each sheet unfolded.

<a id="boutons"></a>
## Your three controls

| Button | Everyday use | During radio or YouTube playback |
|:---:|---|---|
| **K1** | End the conversation and open settings | Volume −10 points |
| **K2** | Close settings, reconnect to Wi-Fi and start listening | Volume +10 points |
| **K3** | Start a conversation from standby or stop an active conversation or alarm | Stop playback |

**To speak**, say “Wesh Manu” or press K3. Wait for the listening dot. A natural pause is enough. Finish with “réponds” if needed. To stop, say **“Stop Manu”** or **“Manu stop”**. A custom stop phrase in K1 replaces both. MANU waits about a second after a short reply and up to 2.2 seconds for an unfinished sentence. Audio direct uses [Gemini’s end-of-speech detection](https://aistudio.google.com/docs/live-api/capabilities). In a noisy or echoing room, K3 acts directly on the device.

> For a full reading, ask “Read the entire text to the last word.” Let MANU finish or interrupt with K3. The optional “réponds” cue belongs at the end of your question. If the connection drops, mention the last passage you heard to resume.

### Things to try

| Topic | Ask MANU… |
|---|---|
| Conversation | “Explain tides as if I were ten.” |
| Personal memory | “Remember that my favourite station is FIP.” |
| Timer | “Set a timer for eight minutes.” |
| Dated reminder | “On 20 December 2027 at 11:25, remind me to get back to the visits file.” |
| Alarm | “Wake me at seven tomorrow.” Then “Five more minutes.” |
| Search | “Find the latest FC Nantes news. When were the articles published?” |
| Weather | “Will it rain in Marseille on Sunday morning?” |
| World radio | “Play French rap radio” or “Find jazz in Japan.” |
| Voice | “Lower your voice.” “Speak English.” “Switch to Franco-Arabic mode.” |
| Eyes | “Give me a wink.” |

During radio playback, say “Wesh Manu”, wait for the volume to drop and give your command within seven seconds. “Baisse le son” lowers the active source. “Baisse ta voix” lowers MANU’s replies. If a stream is unavailable, try a suggested station or a different genre.

**To play a specific song on YouTube**, say in French “Fais-moi écouter Papaoutai de Stromae sur YouTube”. MANU plays one track and returns to standby. K1 lowers the music volume, K2 raises it and K3 stops playback. If local French speech recognition mishears the title, try Gemini’s **Audio direct** mode.

On an existing installation, update the source files and rerun `sudo bash install.sh` to install `yt-dlp` and `mpv`. Playback requires internet access. MANU sends search terms to YouTube without signing in to a personal account. It streams audio from public videos without keeping a copy of the song. Some videos are unavailable.

<a id="installation"></a>
## Install on a new board

### 1 · Gather the hardware

| Component | Target configuration |
|---|---|
| Board | First-generation FriendlyELEC NanoPi NEO, Allwinner H3, 32-bit ARM |
| System | Armbian Debian 13 Trixie Minimal, `armv7l` architecture |
| Display | NanoHat OLED with SSD1306 on I²C0 and K1, K2, K3 buttons |
| Audio | USB microphone and powered speaker on the 3.5 mm jack, or compatible ALSA devices |
| Network | Ethernet for installation and a Linux Wi-Fi adapter supporting `nl80211` access point mode |
| Other | Stable power supply, microSD card of 16 GB or more, phone with a browser |

Download the [NanoPi NEO H3](https://armbian.com/boards/nanopineo) image and follow the [Armbian getting started guide](https://docs.armbian.com/User-Guide_Getting-Started/). Fit the NanoHat with the power off. Connect Ethernet, microphone and adapter, then power up. Complete the Armbian setup via console or SSH.

### 2 · Install the software

Check that `uname -m` reports `armv7l` and `cat /etc/os-release` shows Debian 13. The script also checks the board model. It may reboot the NanoPi to enable I²C and the analogue codec.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

The script installs dependencies, creates the Python environment in `/opt/manu/venv`, downloads Vosk models and enables [manu.service](manu.service). After booting, check `systemctl is-active manu`.

### 3 · Connect from your phone

1. Before going offline, get a [Gemini key from Google AI Studio](https://aistudio.google.com/apikey). Check your account’s Live model quotas and terms.
2. If the radio or a YouTube track is playing, stop it with K3. Press **K1**. A QR code replaces the eyes once the portal is ready. Scan it with your phone, confirm **MANU-SETUP** and stay connected without internet. You can also select it in Wi-Fi settings. If the network is slow to appear, refresh the Wi-Fi list. Press K1 again to restart MANU-SETUP on another channel.
3. The NanoPi generates both codes offline. If you see a network list, select **MANU-SETUP**. Once connected, open the portal notification or scan the second QR code. Alternatively enter **[http://192.168.77.1](http://192.168.77.1)** in your browser.
4. Enter your Wi-Fi details. Open **Conversation**, add the key and select **Enregistrer les réglages**.
5. Press **K2**. The QR code disappears and the eyes return. MANU joins your Wi-Fi. Try “Quelle heure est-il?”

> [!WARNING]
> The nearby setup portal is open by default without a password or code. Anyone in range can read history and change settings. Use it somewhere private and close it with K2 when done. Never publish keys, backups or configuration files.

<a id="voix"></a>
## A voice at your pace

In **K1 → Voix et volume**, choose the language style and character first. **Vitesse de parole** follows your choices. Adjust it from **70 to 140%** in 1% steps. Save before switching combinations.

| French preset | Intonation | Character | Suggested speed¹ |
|---|---|---|---:|
| Banlieue / verlan | Expressive | Pote chambreur | 109 % |
| Pédagogique | Posée | Professeur patient | 78 % |
| Sportif | Dynamique | Commentateur sportif | 122 % |

¹ With “Très marqué” intensity, “Grave” pitch and “Variable et naturel” rhythm. Language, register, intensity, pitch, rhythm, intonation and character form a combination. Set the first one to 95% and the other two keep their speeds. Select the same seven choices to restore 95%.

**100%** keeps the original duration. [The audio engine](manu/tempo.py) uses libsonic to change duration while preserving pitch. It processes replies, announcements and greetings. Radio and alarm tones keep their speed. Gemini’s pauses and diction vary between replies.

### Switch languages by voice

> **You** · Speak Arabic.<br>
> **You** · Now speak Moroccan Arabic.<br>
> **You** · How are you today?<br>
> **You** · Switch back to French.

The switch lasts for the current conversation. Set **Langue de réponse** in K1 for the starting language. You can ask for a variety outside the menu, though vocabulary and regional accuracy may vary. “Translate this word into English” requests a single translation. **Franco-arabe** keeps French as its base.

- **Asking questions in French** · Keep Profils vocaux. MANU transcribes French and can reply in your chosen language.
- **Speaking another language too** · Under Conversation choose Audio direct, save and press K2. Microphone audio goes to Gemini and local speaker identification pauses during the exchange.

### Advanced settings

- **Personnalité** · 24 registers, 22 intonations and 23 characters. Adjust humour, sarcasm, warmth, energy, curiosity, initiative, empathy, formality and playfulness.
- **Personnes** · Enter a first name under **K1 → Conversation → Nouvelle personne**, save and press **K2**. The person gives spoken consent and repeats the three French sentences prompted by MANU. **Profils vocaux** transcribes each request locally in French and sends the text to Gemini. Uncertain matches stay in guest mode. Private memories stay separate from the shared thread. Say “Crée-moi un profil” or “Apprends ma voix” in French. MANU checks for a match first. If your name already exists, open **Profils**, select it and tick **Enregistrer la voix au prochain K2**. Save, then press **K2** to retrain your voice without creating a duplicate.
- **Conversation** · Change **Nom de l’assistant** from Manu to **Léo** and save. Check the wake and stop phrases displayed, then press K2. By default, say “Wesh Léo” or “Léo” to wake the assistant and “Stop Léo” or “Léo stop” to stop it. Custom phrases replace the corresponding variants. The instructions under **Instructions personnalisées pour tous** take priority over character presets and individual instructions.
- **Audio et matériel** · Test the mic and speaker. Adjust gain, noise gate and volumes. The jack needs a powered speaker. A USB cable may supply power only.
- **Visage** · Preview the eyes and adjust shape, expression, blinking and brightness.
- **Musique** · Set up stations and local files. Searches by name, language, genre and country depend on Radio Browser and stream availability.
- **Heure et réveils** · Check time zone, clock, date, repeats and actions. Combine up to 12 steps with announcements, weather, news, music, pauses and stop. Verify each schedule after confirmation.
- **Diagnostic** · Inspect devices, network, storage and service status. Spare keys can take over on errors. Shared quotas still apply.

## What works locally

| On the NanoPi | With internet |
|---|---|
| OLED eyes, buttons and K1 portal | Gemini Live conversation and voice |
| Wake detection and local commands | Search, news and weather |
| Clock, alarm triggering and tones | Announcements generated at trigger time |
| Playing files on the board | Finding and streaming radio stations and YouTube tracks |

Built-in public searches need no extra key. Providers receive relevant search terms. Coverage, dates and availability vary. Ask for sources and verify important facts. Keep a separate alarm for critical deadlines.

<a id="aide"></a>
## Troubleshooting

| Symptom | First check |
|---|---|
| No portal | Stop playback with K3, press K1, join MANU-SETUP and open the HTTP address in panel 02. |
| No wake response | Try K3, test the USB mic and check the wake phrase and gain. |
| Voice not recognised | In **Profils vocaux** mode, say a full sentence after waking MANU. Reopen **K1 → Conversation** to see the last voice check. If you’re still a guest, try speaking alone in a quiet room or select **Voir ou réapprendre les voix**. |
| YouTube track unavailable | Check the internet connection, give the title and artist or try another version of the song. |
| Cut-off reply | Move the mic away from the speaker. Lower gain if echo causes interruptions. |
| Missing first word | Check speaker standby. MANU inserts about 908 ms of silence when opening the jack. |
| Unexpected speed | Check the active profile and all seven choices. Run `dpkg -s libsonic0` on the board. |
| Black screen | Check the service, then disconnect power before checking assembly. Test the bus using `i2cdetect -y 0`. |
| No online conversation | Check Wi-Fi, system date, key and Live model availability. |

<details>
<summary><b>Diagnostic commands on the board</b></summary>

```bash
systemctl is-enabled manu
systemctl status manu --no-pager
sudo journalctl -u manu -b -n 50 --no-pager
arecord -l
aplay -l
nmcli device status
timedatectl
```

Review logs and redact private data before sharing. The service restarts automatically after failure. [The boot check](scripts/bootcheck.py) verifies the installed copy before launch.

</details>

## Update and contribute

In the cloned folder on the board, with Ethernet available, run `git pull --ff-only` then `sudo bash install.sh`. If `settings.json` exists, the script backs up settings in `/var/backups/manu`. Models and music are excluded. Keep a private copy of your media.

| Path | Purpose |
|---|---|
| [main.py](manu/main.py) · [local.py](manu/local.py) | Startup, buttons and local recognition |
| [live.py](manu/live.py) · [tempo.py](manu/tempo.py) | Conversation, interruptions and audio streaming |
| [languages.py](manu/languages.py) · [styles.py](manu/styles.py) · [personality.py](manu/personality.py) | Voice instructions, styles and preference inheritance |
| [home.html](manu/home.html) · [portal.py](manu/portal.py) | Mobile portal and advanced settings |
| [internet.py](manu/internet.py) · [radio.py](manu/radio.py) | Search and media |
| [alarms.py](manu/alarms.py) · [scenarios.py](manu/scenarios.py) | Scheduling and action sequences |
| `/var/lib/manu` | Private data, models and music |

To test on Linux, install `libsonic0` and run these checks from the repository root.

```bash
bash -n install.sh
python3 -m compileall -q manu
python3 -m unittest discover -v
```

The [test suite](.github/workflows/tests.yml) checks speed memory and the duration and pitch of processed signals, among other things. Also test the microphone, jack and display on the device.

---

**MANU** · Project by [s00r1](https://github.com/s00r1) · [MIT licence](LICENSE) · [Changelog](CHANGELOG.md)

The repository licence covers project code and documentation. Dependencies, downloaded models, external services and radio streams retain their own terms.

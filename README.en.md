[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

# MANU 1.0.1 · User guide

MANU is a voice companion with animated eyes for the NanoPi NEO v1 H3 and NanoHat OLED. Vosk handles French commands locally. Gemini Live provides online conversation.

[**Download · PDF**](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-EN-v1.0.1.pdf)　·　[ZIP](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-v1.0.1.zip)　·　[GitHub Releases](https://github.com/s00r1/MANU/releases/tag/v1.0.1)

Print four single-sided A4 sheets in portrait at 100%. Fold along the two dotted lines on each sheet.

## Install or update

Start with Armbian Debian 13 Minimal (armv7l), Ethernet and a microSD card of at least 16 GB. Run these commands on the board. The installer may reboot it.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

To update an existing checkout, back up your data and music, run git pull --ff-only and repeat the last command. Check the service and audio devices below. Never share keys or private logs.

```bash
systemctl is-active manu
systemctl is-enabled manu
arecord -l
aplay -l
sudo journalctl -u manu -b -n 50 --no-pager
```

## 01 · Meet MANU

1. With power off, fit the NanoHat. Connect a USB mic and a Wi-Fi adapter with access point support. Plug a powered speaker into the audio jack.
2. Power on and wait for the eyes. On first use, follow panel 02. Otherwise wait for Wi-Fi.
3. Say “Wesh Manu” or press K3. Wait for the listening dot, ask your question and pause.

## 02 · Connect to Wi-Fi

1. Get a compatible Gemini key at aistudio.google.com/apikey before pressing K1. Stop the radio first.
2. Scan the screen’s QR code or join MANU-SETUP manually. Accept the connection without Internet. If no page opens, scan the new QR code or visit http://192.168.77.1.
3. Enter your Wi-Fi name and password. Add the key under Conversation. Save and press K2. The eyes return while Wi-Fi reconnects.

## 03 · Three buttons

1. K1 opens settings. While the radio plays, it lowers the radio volume by 10 points.
2. K2 exits setup and starts listening. While the radio plays, it raises the volume by 10 points.
3. K3 starts a conversation from standby or stops speech, thinking, radio or an alarm. Use K2 to leave settings.

## 04 · Read the eyes

1. A pulsing dot means MANU is listening. Pause naturally. End with “réponds” to request an immediate answer.
2. Raised eyebrows mean MANU is thinking. Bars under the eyes follow its voice. Use K3 if it cannot hear you.
3. “Stop Manu” or “Manu stop” ends the conversation. A custom stop phrase in Conversation replaces both.

## 05 · Choose a voice

1. In K1 → Voix et volume, choose a Gemini voice and response language. Read the example under the style menu.
2. Try Banlieue / verlan for French slang or Franco-arabe for French with Arabic expressions. Adjust intensity, character and intonation.
3. Set pitch, pace and answer length under Rythme et façon de parler. Advanced controls include humour and sarcasm. Save, then press K2.

## 06 · Speech speed

1. Language, register, intensity, character, intonation, pitch and rhythm set the suggested speed.
2. Move Vitesse de parole from 70 to 140%. At 100% the generated audio plays at its original speed. Try 90% for explanations.
3. Save before switching styles. Each combination remembers its own speed. Personal settings take priority. Radio speed stays unchanged.

## 07 · Voice profiles

1. Under Conversation choose Profils vocaux. With consent, start training under Personnes and follow the prompts in a quiet room.
2. If identification fails, MANU may use the guest profile. Turn off music and speak alone. Retrain if necessary.
3. Set individual voices and preferences. Manage history and memories in advanced settings. In groups, take turns.

## 08 · Sound and display

1. Under Audio et matériel, select the USB mic and jack or USB output. Start quietly. The microphone test plays back a short recording.
2. Move the speaker away from the mic. Reduce gain if MANU interrupts itself. Increase it gradually if your voice is too faint.
3. Adjust voice, alarm and radio volumes separately. Under Visage preview eye shape, brightness, blinking and expression.

## 09 · Alarms and reminders

1. Check the time zone under Heure et réveils. Try “Mets un minuteur de huit minutes” for an eight-minute timer.
2. In direct audio, try “Remind me on 20 December 2027 at 11:25 to review the file.” Verify the date, message and repeat settings.
3. K3 stops the alarm. “Encore cinq minutes” snoozes it. Keep power on and use a backup for critical reminders.

## 10 · Radio and music

1. Request a station, genre, country or language. Try “Mets une radio de jazz au Japon”. Manage favourites and local files under Musique.
2. If a stream fails, accept an alternative. Say “Wesh Manu”, wait for the volume to drop, then say “coupe la radio”, or press K3.
3. “Baisse ta voix” lowers MANU’s voice. “Baisse le son” lowers the active source. Use K1 and K2 during playback.

## 11 · Online searches

1. Include the location and time period. In direct audio ask “Will it rain in Nantes on Saturday?” or ask about your team.
2. Ask for dates and sources. Coverage varies and results may be outdated or incorrect.
3. Try “Tomorrow at eight, give me the weather, then the news and start RTL2.” Check the schedule. Live data is retrieved when it runs.

## 12 · Troubleshooting

1. No answer? Try K3 and the audio tests. Check Wi-Fi, key and quota under Diagnostic. Repeat panel 02 if the network changed.
2. Black screen? Check power. Disconnect power before reseating the NanoHat. Ask the installer to check the service and I²C bus.
3. MANU-SETUP is open by default. Nearby people can access settings and history. Close it with K2 and avoid sharing sensitive information.

## 13 · Switch languages

1. Say “Parle en anglais” to switch to English and “Reviens au français” to switch back. Set Langue de réponse in K1 for future conversations.
2. Ask for British English or Moroccan Arabic. Dialect accuracy depends on Gemini.
3. To translate once, ask “Translate good evening into Italian.” That does not request a permanent switch.

## 14 · Speak English

1. Profils vocaux recognises speakers and transcribes French locally. Gemini receives text and can reply in another language.
2. To speak English, use K1 → Conversation → Reconnaissance → Audio direct. Save and press K2. Audio goes to Gemini and local speaker identification pauses.
3. Local commands remain French. If a dialect is unclear, try the standard language. Use K3 if voice control fails.

## 15 · Build a routine

1. In Heure et réveils, choose the time, days, repeat pattern and alarm volume.
2. Combine up to 12 steps including a chime, message, weather, pause, joke, news, question, music and playback stop.
3. Test it two minutes ahead. Check the spoken message. Online speech needs Internet and a valid key. K3 stops an active alarm.

## 16 · Project and support

1. After K2, scan this code or type the address below to open the project and download updates.
2. For help, include the version and button sequence. Remove passwords, keys and private conversations.

[https://github.com/s00r1/MANU](https://github.com/s00r1/MANU)

[MIT](LICENSE) · [CHANGELOG](CHANGELOG.md)

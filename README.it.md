[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

![MANU · Uno sguardo, una voce, tre pulsanti](docs/manu.svg)

<p align="center">
  <a href="https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-IT-v1.0.4.pdf"><b>Scarica il manuale · PDF A4</b></a>　·　
  <a href="#installation">Installazione</a>　·　
  <a href="#voix">Voce e velocità</a>　·　
  <a href="#aide">Risoluzione dei problemi</a>　·　
  <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <img alt="Versione 1.0.4" src="https://img.shields.io/badge/MANU-1.0.4-006D67">
  <img alt="Processore Allwinner H3" src="https://img.shields.io/badge/ARMv7-H3-163751">
  <a href="https://github.com/s00r1/MANU/actions/workflows/tests.yml"><img alt="Test Python" src="https://github.com/s00r1/MANU/actions/workflows/tests.yml/badge.svg"></a>
</p>

### MANU 1.0.4 · Nome dell’assistente, profili vocali e YouTube

[**Scarica il manuale utente (PDF)**](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guide-IT-v1.0.4.pdf) · [Leggi online](docs/guides/MANU-Guide-IT-v1.0.4.pdf) · [Scarica MANU (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-v1.0.4.zip) · [Tutti i manuali (ZIP)](https://github.com/s00r1/MANU/releases/download/v1.0.4/MANU-Guides-v1.0.4.zip) · [Versione 1.0.4](https://github.com/s00r1/MANU/releases/tag/v1.0.4)

In **K1 → Conversation** puoi cambiare il nome di MANU, impostare istruzioni comuni che hanno la precedenza e vedere chi ha riconosciuto MANU nell’ultima richiesta. Per ascoltare un brano su YouTube, indica titolo e artista.

**«Wesh Manu, domani alle otto dimmi che tempo farà a Nantes e poi accendi la radio.»**

MANU è un assistente vocale francofono per **NanoPi NEO v1 H3**. Il NanoHat OLED gli dà due occhi espressivi. Un puntino pulsa quando ascolta, le sopracciglia si alzano quando riflette e un’onda segue la voce. Dopo la configurazione puoi tenere il telefono in tasca.

Vosk riconosce sul dispositivo la frase di attivazione e i comandi locali. La conversazione online e la sintesi vocale usano Gemini Live e richiedono Internet e una chiave compatibile.

> **MANU è già configurato?** Parti dai [tre pulsanti](#boutons). Vuoi regalarlo? Stampa la [guida tascabile](docs/guides/MANU-Guide-IT-v1.0.4.pdf) su un solo lato in formato A4 verticale al 100%. Piega ogni foglio lungo le due linee tratteggiate senza tagliarlo. Il riquadro 16 contiene il codice QR e l’indirizzo completo del repository. Apri i fogli e leggi i 16 riquadri da sinistra a destra.

<a id="boutons"></a>
## I tre pulsanti

| Pulsante | Uso quotidiano | Durante la riproduzione della radio o di YouTube |
|:---:|---|---|
| **K1** | Termina la conversazione e apre le impostazioni | Volume −10 punti |
| **K2** | Chiude le impostazioni, si ricollega al Wi-Fi e ascolta | Volume +10 punti |
| **K3** | Avvia una conversazione in standby o interrompe la conversazione o la sveglia in corso | Interrompe la riproduzione |

**Per parlare**, di’ «Wesh Manu» o premi K3. Aspetta il puntino di ascolto. Basta una pausa naturale. Se serve, concludi con «réponds». Per fermarlo di’ **«Stop Manu»** o **«Manu stop»**. Una frase personalizzata in K1 sostituisce entrambe. MANU attende circa un secondo dopo una risposta breve e fino a 2,2 secondi se la frase è incompleta. Audio direct usa il [rilevamento di fine parlato di Gemini](https://aistudio.google.com/docs/live-api/capabilities). In caso di rumore o eco, K3 agisce direttamente sul dispositivo.

> Per una lettura completa chiedi «Leggi tutto il testo fino all’ultima parola». Lascia finire MANU o interrompilo con K3. Il comando facoltativo «réponds» va alla fine della tua domanda. Se cade la connessione, indica l’ultimo passaggio ascoltato per riprendere.

### Frasi da provare

| Argomento | Chiedi a MANU… |
|---|---|
| Conversazione | «Spiegami le maree come se avessi dieci anni.» |
| Memoria personale | «Ricorda che la mia stazione preferita è FIP.» |
| Timer | «Imposta un timer di otto minuti.» |
| Promemoria con data | «Il 20 dicembre 2027 alle 11:25 ricordami di riprendere il fascicolo delle visite.» |
| Sveglia | «Svegliami domani alle sette.» Poi «Ancora cinque minuti.» |
| Ricerca | «Cerca le ultime notizie sul FC Nantes. Quando sono usciti gli articoli?» |
| Meteo | «Domenica mattina pioverà a Marsiglia?» |
| Radio dal mondo | «Metti una radio di rap francese» o «Cerca jazz in Giappone.» |
| Voce | «Abbassa la voce.» «Parla inglese.» «Passa alla modalità franco-araba.» |
| Occhi | «Fammi l’occhiolino.» |

Con la radio accesa di’ «Wesh Manu», aspetta che il volume scenda e dai il comando entro sette secondi. «Baisse le son» abbassa il volume della sorgente attiva, «Baisse ta voix» quello delle risposte. Se il flusso non è disponibile, prova una stazione suggerita o un altro genere.

**Per ascoltare un brano specifico su YouTube**, di’ in francese «Fais-moi écouter Papaoutai de Stromae sur YouTube». MANU riproduce un solo brano e torna in standby. K1 abbassa il volume della musica, K2 lo alza e K3 interrompe la riproduzione. Se il riconoscimento vocale locale in francese fraintende il titolo, prova la modalità **Audio direct** di Gemini.

Se MANU è già installato, aggiorna il codice e riesegui `sudo bash install.sh` per installare `yt-dlp` e `mpv`. Per la riproduzione serve una connessione a Internet. MANU invia i termini di ricerca a YouTube senza accedere a un account personale. Riproduce in streaming l’audio dei video pubblici senza conservare una copia del brano. Alcuni video non sono disponibili.

<a id="installation"></a>
## Installazione su una nuova scheda

### 1 · Prepara l’hardware

| Componente | Configurazione prevista |
|---|---|
| Scheda | FriendlyELEC NanoPi NEO di prima generazione, Allwinner H3, ARM a 32 bit |
| Sistema | Armbian Debian 13 Trixie Minimal, architettura `armv7l` |
| Schermo | NanoHat OLED con SSD1306 su I²C0 e pulsanti K1, K2, K3 |
| Audio | Microfono USB e altoparlante amplificato sul jack da 3,5 mm o dispositivi ALSA compatibili |
| Rete | Ethernet per l’installazione e adattatore Wi-Fi Linux con modalità punto di accesso `nl80211` |
| Altro | Alimentatore stabile, microSD da almeno 16 GB, telefono con browser |

Scarica l’immagine per [NanoPi NEO H3](https://armbian.com/boards/nanopineo) e segui la [guida introduttiva di Armbian](https://docs.armbian.com/User-Guide_Getting-Started/). Monta il NanoHat a corrente scollegata. Collega Ethernet, microfono e adattatore, poi accendi. Completa la configurazione di Armbian da console o SSH.

### 2 · Installa il software

Verifica che `uname -m` restituisca `armv7l` e `cat /etc/os-release` mostri Debian 13. Lo script controlla anche il modello della scheda e può riavviare il NanoPi per attivare I²C e il codec analogico.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Lo script installa le dipendenze, crea l’ambiente Python in `/opt/manu/venv`, scarica i modelli Vosk e abilita [manu.service](manu.service). Dopo l’avvio verifica con `systemctl is-active manu`.

### 3 · Collegati dal telefono

1. Prima di scollegarti, procurati una [chiave Gemini su Google AI Studio](https://aistudio.google.com/apikey). Controlla le quote e le condizioni del modello Live per il tuo account.
2. Se stai ascoltando la radio o un brano su YouTube, interrompi la riproduzione con K3. Premi **K1**. Quando il portale è pronto, un codice QR sostituisce gli occhi. Scansionalo, conferma **MANU-SETUP** e resta connesso anche senza Internet. Puoi scegliere la rete anche nelle impostazioni Wi-Fi. Se la rete tarda a comparire, aggiorna l’elenco Wi-Fi. Premi di nuovo K1 per riavviare MANU-SETUP su un altro canale.
3. Il NanoPi genera entrambi i codici offline. Se vedi un elenco di reti, scegli **MANU-SETUP**. Una volta connesso, apri la notifica del portale o scansiona il secondo codice QR. In alternativa digita **[http://192.168.77.1](http://192.168.77.1)** nel browser.
4. Inserisci i dati Wi-Fi. Apri **Conversation**, aggiungi la chiave e seleziona **Enregistrer les réglages**.
5. Premi **K2**. Il codice QR scompare, tornano gli occhi e MANU si collega al Wi-Fi. Prova «Quelle heure est-il ?».

> [!WARNING]
> Per impostazione predefinita il portale locale è aperto senza password né codice. Chiunque sia nelle vicinanze può leggere la cronologia e modificare le impostazioni. Usalo in un luogo privato e chiudilo con K2. Non pubblicare mai chiavi, backup o file di configurazione.

<a id="voix"></a>
## Una voce al tuo ritmo

In **K1 → Voix et volume** scegli prima stile linguistico e personaggio. **Vitesse de parole** si adatta alla scelta. Regolala dal **70 al 140%** a passi di un punto percentuale. Salva prima di cambiare combinazione.

| Registro francese | Intonazione | Personaggio | Velocità suggerita¹ |
|---|---|---|---:|
| Banlieue / verlan | Expressive | Pote chambreur | 109 % |
| Pédagogique | Posée | Professeur patient | 78 % |
| Sportif | Dynamique | Commentateur sportif | 122 % |

¹ Con intensità «Très marqué», altezza «Grave» e ritmo «Variable et naturel». Lingua, registro, intensità, altezza, ritmo, intonazione e personaggio definiscono una combinazione. Imposta la prima al 95% e le altre due resteranno invariate. Seleziona le stesse sette opzioni per ritrovare il 95%.

Il **100%** mantiene la durata originale. [Il motore audio](manu/tempo.py) usa libsonic per modificare la durata preservando l’altezza della voce. Elabora risposte, annunci e saluti. Radio e suonerie mantengono la loro velocità. Le pause e la dizione di Gemini variano tra le risposte.

### Cambiare lingua a voce

> **Tu** · Parla arabo.<br>
> **Tu** · Ora parla arabo marocchino.<br>
> **Tu** · Come stai oggi?<br>
> **Tu** · Torna al francese.

Il cambio vale per la conversazione in corso. Imposta **Langue de réponse** in K1 per la lingua iniziale. Puoi chiedere varietà fuori menu, con risultati variabili per lessico e precisione regionale. «Traduci questa parola in inglese» richiede una sola traduzione. **Franco-arabe** mantiene il francese come base.

- **Domande in francese** · Mantieni Profils vocaux. MANU trascrive il francese e può rispondere nella lingua scelta.
- **Parlare anche in un’altra lingua** · In Conversation scegli Audio direct, salva e premi K2. L’audio del microfono va a Gemini e l’identificazione locale del parlante si sospende durante lo scambio.

### Impostazioni avanzate

- **Personnalité** · 24 registri, 22 intonazioni e 23 personaggi. Regola umorismo, sarcasmo, calore, energia, curiosità, iniziativa, empatia, formalità e giocosità.
- **Personnes** · Inserisci un nome in **K1 → Conversation → Nouvelle personne**, salva e premi **K2**. La persona dà il consenso a voce e ripete le tre frasi in francese proposte da MANU. **Profils vocaux** trascrive ogni richiesta in francese sul dispositivo e invia il testo a Gemini. In caso di dubbio si usa la modalità ospite. I ricordi privati restano separati dalla conversazione di gruppo. Di’ in francese «Crée-moi un profil» o «Apprends ma voix». MANU verifica prima se riconosce la tua voce. Se il nome esiste già, selezionalo in **Profils** e spunta **Enregistrer la voix au prochain K2**. Salva e premi **K2** per registrare di nuovo la voce senza duplicare il profilo.
- **Conversation** · In **Nom de l’assistant** sostituisci Manu con **Léo** e salva. Controlla le frasi di attivazione e di arresto visualizzate, poi premi K2. Con le impostazioni predefinite, di’ «Wesh Léo» o «Léo» per attivarlo e «Stop Léo» o «Léo stop» per fermarlo. Le frasi personalizzate sostituiscono le varianti corrispondenti. Le indicazioni in **Instructions personnalisées pour tous** hanno la precedenza sul personaggio e sulle istruzioni individuali.
- **Audio et matériel** · Prova microfono e altoparlante. Regola guadagno, soglia del rumore e volumi. Il jack richiede un altoparlante amplificato. Il cavo USB potrebbe fornire solo alimentazione.
- **Visage** · Visualizza gli occhi in anteprima e regola forma, espressione, battito delle palpebre e luminosità.
- **Musique** · Configura stazioni e file locali. La ricerca per nome, lingua, genere e paese dipende da Radio Browser e dai flussi disponibili.
- **Heure et réveils** · Controlla fuso orario, ora, data, ripetizioni e azioni. Combina fino a 12 passaggi con annunci, meteo, notizie, musica, pause e arresto. Ricontrolla ogni programma dopo la conferma.
- **Diagnostic** · Verifica dispositivi, rete, spazio e stato del servizio. In caso di errore possono subentrare chiavi di riserva. Restano valide le quote condivise.

## Cosa funziona in locale

| Sul NanoPi | Con Internet |
|---|---|
| Occhi OLED, pulsanti e portale K1 | Conversazione e voce Gemini Live |
| Attivazione e comandi locali | Ricerca, notizie e meteo |
| Orologio, attivazione sveglie e suonerie | Annunci generati al momento dell’attivazione |
| Riproduzione dei file sulla scheda | Ricerca e ascolto di stazioni radio e brani su YouTube |

Le ricerche pubbliche integrate non richiedono altre chiavi. I fornitori ricevono i termini di ricerca pertinenti. Copertura, aggiornamento e disponibilità variano. Chiedi le fonti e verifica i dati importanti. Usa una sveglia di riserva per le scadenze cruciali.

<a id="aide"></a>
## Risoluzione dei problemi

| Sintomo | Primo controllo |
|---|---|
| Portale assente | Interrompi la riproduzione con K3, premi K1, collegati a MANU-SETUP e apri l’indirizzo HTTP del riquadro 02. |
| Nessuna risposta | Prova K3, testa il microfono USB e verifica frase di attivazione e guadagno. |
| Voce non riconosciuta | In modalità **Profils vocaux**, pronuncia una frase completa dopo aver attivato MANU. Riapri **K1 → Conversation** per vedere il risultato dell’ultima verifica. Se resti in modalità ospite, riprova da solo in un luogo tranquillo o scegli **Voir ou réapprendre les voix**. |
| Brano di YouTube non disponibile | Controlla la connessione a Internet, indica titolo e artista o prova un’altra versione del brano. |
| Risposta interrotta | Allontana il microfono dall’altoparlante. Riduci il guadagno se l’eco causa interruzioni. |
| Prima parola mancante | Verifica lo standby dell’altoparlante. MANU inserisce circa 908 ms di silenzio quando apre il jack. |
| Velocità inattesa | Controlla il profilo attivo e le sette opzioni. Esegui `dpkg -s libsonic0` sulla scheda. |
| Schermo nero | Controlla il servizio, poi scollega la corrente prima di verificare il montaggio. Prova il bus con `i2cdetect -y 0`. |
| Conversazione online assente | Verifica Wi-Fi, data di sistema, chiave e disponibilità del modello Live. |

<details>
<summary><b>Comandi diagnostici sulla scheda</b></summary>

```bash
systemctl is-enabled manu
systemctl status manu --no-pager
sudo journalctl -u manu -b -n 50 --no-pager
arecord -l
aplay -l
nmcli device status
timedatectl
```

Controlla i log e oscura i dati privati prima di condividerli. Il servizio si riavvia automaticamente dopo un errore. [Il controllo all’avvio](scripts/bootcheck.py) verifica la copia installata prima dell’esecuzione.

</details>

## Aggiornare e contribuire

Nella cartella clonata sulla scheda, con Ethernet disponibile, esegui `git pull --ff-only` e poi `sudo bash install.sh`. Se esiste `settings.json`, lo script salva le impostazioni in `/var/backups/manu`. Modelli e musica sono esclusi. Conserva una copia privata dei tuoi contenuti.

| Percorso | Funzione |
|---|---|
| [main.py](manu/main.py) · [local.py](manu/local.py) | Avvio, pulsanti e riconoscimento locale |
| [live.py](manu/live.py) · [tempo.py](manu/tempo.py) | Conversazione, interruzioni e streaming audio |
| [languages.py](manu/languages.py) · [styles.py](manu/styles.py) · [personality.py](manu/personality.py) | Istruzioni vocali, stili ed ereditarietà delle preferenze |
| [home.html](manu/home.html) · [portal.py](manu/portal.py) | Portale mobile e impostazioni avanzate |
| [internet.py](manu/internet.py) · [radio.py](manu/radio.py) | Ricerca e contenuti multimediali |
| [alarms.py](manu/alarms.py) · [scenarios.py](manu/scenarios.py) | Programmazione e sequenze di azioni |
| `/var/lib/manu` | Dati privati, modelli e musica |

Per i test su Linux installa `libsonic0` ed esegui queste verifiche dalla radice del repository.

```bash
bash -n install.sh
python3 -m compileall -q manu
python3 -m unittest discover -v
```

[La suite di test](.github/workflows/tests.yml) verifica tra l’altro la memorizzazione della velocità, la durata e l’altezza dei segnali elaborati. Prova anche microfono, jack e schermo sul dispositivo.

---

**MANU** · Progetto di [s00r1](https://github.com/s00r1) · [Licenza MIT](LICENSE) · [Cronologia delle modifiche](CHANGELOG.md)

La licenza del repository copre codice e documentazione del progetto. Dipendenze, modelli scaricati, servizi esterni e flussi radio mantengono le proprie condizioni.

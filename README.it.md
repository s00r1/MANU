[Français](README.md) · [العربية](README.ar.md) · [English](README.en.md) · [Deutsch](README.de.md) · [简体中文](README.zh.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [한국어](README.ko.md) · [Türkçe](README.tr.md) · [Русский](README.ru.md)

# MANU 1.0.1 · Manuale utente

MANU è un assistente vocale con occhi animati per NanoPi NEO v1 H3 e NanoHat OLED. Vosk riconosce i comandi locali in francese. Per conversare online usa Gemini Live.

[**Scarica · PDF**](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-Guide-IT-v1.0.1.pdf)　·　[ZIP](https://github.com/s00r1/MANU/releases/download/v1.0.1/MANU-v1.0.1.zip)　·　[GitHub Releases](https://github.com/s00r1/MANU/releases/tag/v1.0.1)

Stampa quattro fogli A4 in verticale, solo fronte, al 100%. Piega ogni foglio lungo le due linee tratteggiate.

## Installazione e aggiornamento

Prepara Armbian Debian 13 Minimal (armv7l), Ethernet e una microSD da almeno 16 GB. Esegui i comandi sulla scheda. Il programma può riavviarla.

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/s00r1/MANU.git
cd MANU
sudo bash install.sh
```

Prima di aggiornare salva dati e musica. Esegui git pull --ff-only nella cartella del progetto e ripeti l’ultimo comando. Verifica servizio e audio. Non pubblicare registri privati.

```bash
systemctl is-active manu
systemctl is-enabled manu
arecord -l
aplay -l
sudo journalctl -u manu -b -n 50 --no-pager
```

## 01 · Primi passi

1. A scheda spenta, monta il NanoHat. Collega microfono USB e adattatore Wi-Fi con modalità access point. Collega una cassa amplificata all’uscita audio.
2. Accendi e attendi la comparsa degli occhi. Al primo avvio segui il riquadro 02. In seguito basta attendere la connessione.
3. Di’ «Wesh Manu» o premi K3. Aspetta il punto di ascolto, fai la domanda e lascia una pausa.

## 02 · Configurare il Wi-Fi

1. Procurati una chiave Gemini compatibile su aistudio.google.com/apikey. Ferma la radio e premi K1.
2. Scansiona il QR sul display o scegli MANU-SETUP. Accetta la connessione senza Internet. Se non appare la pagina, scansiona il nuovo QR o apri http://192.168.77.1.
3. Inserisci nome e password della rete. Aggiungi la chiave in Conversation. Salva e premi K2. Gli occhi tornano subito mentre MANU si collega.

## 03 · I tre pulsanti

1. K1 apre le impostazioni. Con la radio accesa riduce il volume di dieci punti.
2. K2 chiude le impostazioni e attiva l’ascolto. Con la radio accesa aumenta il volume di dieci punti.
3. K3 avvia una conversazione a riposo oppure interrompe voce, elaborazione, radio o sveglia. Per uscire dalle impostazioni usa K2.

## 04 · Capire lo sguardo

1. Il punto pulsante indica che MANU ascolta. Fai una pausa quando hai finito. Per sollecitare la risposta di’ «réponds».
2. Le sopracciglia indicano che MANU sta pensando. Le barre seguono la sua voce. Se non ti sente, premi K3.
3. «Stop Manu» o «Manu stop» termina la conversazione. Una frase di arresto personalizzata in Conversation sostituisce entrambe.

## 05 · Scegliere la voce

1. In K1 → Voix et volume scegli una voce Gemini e la lingua di risposta. Leggi l’esempio sotto il menu dello stile.
2. Banlieue / verlan usa il gergo francese. Franco-arabe mescola francese ed espressioni arabe. Imposta intensità, carattere e intonazione.
3. In Rythme et façon de parler regola altezza, ritmo e lunghezza delle risposte. Le opzioni avanzate includono umorismo e sarcasmo. Salva e premi K2.

## 06 · Velocità della voce

1. Lingua, registro, intensità, carattere, intonazione, altezza e ritmo determinano la velocità proposta.
2. Sposta Vitesse de parole tra 70 e 140%. Il 100% mantiene la velocità originale. Prova il 90% per le spiegazioni.
3. Salva prima di cambiare stile. Ogni combinazione conserva il proprio valore. Il profilo personale ha la precedenza. La radio resta invariata.

## 07 · Profili vocali

1. In Conversation scegli Profils vocaux. Con il consenso della persona, avvia l’apprendimento in Personnes. Segui le istruzioni in un luogo tranquillo.
2. Se ha dubbi MANU può usare il profilo ospite. Spegni la musica e parla da solo. Se necessario ripeti la procedura.
3. Personalizza voce e preferenze. Gestisci cronologia e ricordi nelle impostazioni avanzate. In gruppo parlate a turno.

## 08 · Audio e schermo

1. In Audio et matériel seleziona microfono USB e uscita jack o USB. Inizia a basso volume. Il test riproduce una breve registrazione.
2. Allontana il microfono dalla cassa. Riduci il guadagno se MANU si interrompe da solo. Alzalo gradualmente se non ti sente.
3. Voce, sveglie e radio hanno volumi separati. In Visage modifica forma degli occhi, luminosità, battito delle palpebre ed espressività.

## 09 · Sveglie e promemoria

1. Verifica il fuso orario in Heure et réveils. «Mets un minuteur de huit minutes» avvia un timer di otto minuti.
2. In audio diretto prova «Ricordami il 20 dicembre 2027 alle 11:25 di controllare la pratica». Controlla data, testo e ripetizioni.
3. K3 ferma la sveglia. «Encore cinq minutes» la rinvia. Lascia la scheda accesa. Per impegni importanti usa anche una seconda sveglia.

## 10 · Radio e musica

1. Chiedi una stazione per nome, genere, paese o lingua. Prova «Mets une radio de jazz au Japon». Gestisci preferiti e file locali in Musique.
2. Se il flusso non parte, accetta un’alternativa. Di’ «Wesh Manu», attendi che il volume scenda e di’ «coupe la radio». Oppure premi K3.
3. «Baisse ta voix» abbassa la voce di MANU. «Baisse le son» agisce sulla sorgente attiva. Per la radio usa K1 e K2.

## 11 · Cercare in rete

1. Specifica luogo e periodo. In audio diretto chiedi «Pioverà sabato a Nantes?» o le ultime notizie della tua squadra.
2. Chiedi fonte e data. I risultati possono essere superati o inesatti.
3. Prova «Domani alle otto dammi il meteo e le notizie, poi avvia RTL2». Verifica l’orario. Le informazioni vengono cercate al momento previsto.

## 12 · Risolvere problemi

1. Nessuna risposta? Prova K3 e i test audio. In Diagnostic controlla rete, chiave e quota. Per cambiare rete torna al riquadro 02.
2. Schermo nero? Controlla l’alimentazione. Scollegala prima di riposizionare il NanoHat. Fai verificare servizio e bus I²C.
3. MANU-SETUP è aperta per impostazione predefinita. Chi è vicino può consultare cronologia e impostazioni. Chiudila con K2. Evita dati sensibili.

## 13 · Cambiare lingua

1. Di’ «Parle en italien» per l’italiano oppure «Reviens au français» per il francese. Imposta la lingua iniziale in Langue de réponse.
2. Puoi chiedere inglese britannico o arabo marocchino. La precisione delle varianti dipende da Gemini.
3. Per una sola traduzione chiedi «Traduci buonasera in inglese». La lingua della conversazione rimane la stessa.

## 14 · Parlare in italiano

1. Profils vocaux identifica chi parla e trascrive il francese sulla scheda. Gemini riceve il testo e può rispondere in italiano.
2. Per parlare italiano apri K1 → Conversation → Reconnaissance → Audio direct. Salva e premi K2. L’audio va a Gemini e l’identificazione locale si interrompe.
3. I comandi locali restano in francese. Se il dialetto non è chiaro, prova l’italiano standard. Puoi sempre interrompere con K3.

## 15 · Creare una sequenza

1. In Heure et réveils scegli ora, giorni, ripetizioni e volume della sveglia.
2. Combina fino a 12 azioni tra segnale, messaggio, meteo, pausa, battuta, notizie, domanda, musica e arresto della riproduzione.
3. Prova un avviso tra due minuti e controlla che si senta. La voce online richiede Internet e una chiave valida. K3 ferma la sveglia.

## 16 · Progetto e assistenza

1. Dopo K2 scansiona questo codice o digita l’indirizzo per aprire il progetto e scaricare gli aggiornamenti.
2. Per chiedere aiuto indica versione e tasti premuti. Rimuovi chiavi, password e conversazioni private.

[https://github.com/s00r1/MANU](https://github.com/s00r1/MANU)

[MIT](LICENSE) · [CHANGELOG](CHANGELOG.md)

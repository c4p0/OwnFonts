---
title: "Guida all'uso"
description: "Come creare, regolare e installare il tuo font con OwnFonts, passo per passo."
layout: "legal"
translation_note: false
updated: "17 dicembre 2026"
---

Con OwnFonts la tua scrittura diventa un font che puoi installare sul computer o usare in un sito web. Ti servono solo una stampante (o un tablet per disegnare sul PDF), un pennarello nero e uno scanner o il cellulare. È gratuito e non serve un account per creare un font.

## 1. Scegli un modello {#plantilla}

In «Scegli il tuo modello» ci sono modelli per sei scritture: latina, greca, cirillica, giapponese, cinese e coreana. Per l'alfabeto latino:

| Modello | A cosa serve |
|---|---|
| Maiuscole | Insegne e titoli: solo maiuscole, numeri e segni |
| Base | Uso quotidiano: maiuscole, minuscole, numeri, ñ e punteggiatura |
| Base + simboli | Testi con simboli: il precedente più @ # € % & e altri |
| Base + diacritici | Polacco, curdo, olandese: ą ę ż ł, ç ê î û ş, è ë ï… |
| Completo | Massima copertura |

Più caratteri disegni, più completo sarà il font. Non serve disegnare le lettere accentate o con dieresi: vengono composte dalla lettera e dall'accento che disegni. Premi «Scarica il PDF» e stampa tutte le pagine al **100 %**, senza «adatta alla pagina».

## 2. Compilalo {#rellenar}

La sezione «Come compilare il modello» della pagina iniziale lo mostra con un'animazione. In breve:

- Ogni casella ha tre linee grigie: la **linea di base**, su cui poggiano tutte le lettere; quella **centrale**, che segna l'altezza delle minuscole; e quella **superiore**, per maiuscole e numeri.
- Le lettere con aste ascendenti (b, d, h, k, l, t) arrivano alla linea superiore; quelle discendenti (g, j, p, q, y) scendono sotto la linea di base.
- Usa un pennarello o una penna **nera** con tratto deciso. Disegna dentro la casella, senza toccare i bordi né il carattere stampato.
- Mantieni la stessa dimensione per tutte le lettere: il font risulterà uniforme.
- Se sbagli, meglio ristampare la pagina che cancellare.

## 3. Scansionalo e caricalo {#subir}

- Scansiona ogni pagina intera, dritta e ben illuminata. Con il cellulare, fotografala dall'alto, senza ombre e senza tagliare i bordi del foglio.
- **PNG** è il formato più veloce (circa un minuto); va bene anche JPEG, mentre il PDF richiede un po' di più. Massimo 50 MB per file.
- In «Carica il tuo modello» scrivi il «Nome del tuo font», scegli il «Modello che hai usato» (quello che hai stampato) e carica ogni pagina nella sua casella. Se hai un PDF con tutte le pagine, caricalo nella prima e lascia vuote le altre.
- Se il modello non corrisponde o una pagina non viene riconosciuta, OwnFonts te lo dirà: controlla di aver scelto il modello giusto e che la foto mostri il foglio intero.

## 4. Scarica il tuo font {#descargar}

Al termine vedrai un testo scritto con il tuo font e i pulsanti di download:

- **TTF** o **OTF** per installarlo sul computer; **WOFF2** per usarlo in un sito web.
- «Campione PDF»: un foglio con il tuo font in varie dimensioni e tutti i suoi caratteri.
- Se sono rimasti caratteri non disegnati, vengono elencati: appariranno con un altro font.

Il tuo font resta salvato su OwnFonts e non scade, ma non compare in nessun elenco: scaricalo ora. In questo browser lo vedrai anche nell’editor, in «Generati in questo browser». Con un account puoi spuntare «Salva nel mio account» (privato, fino a 20 font) per ritrovarlo in «I miei font». «Condividi il mio font con la community» lo pubblica con la licenza libera che scegli; senza accesso viene pubblicato come «Sconosciuto» e non potrai rimuoverlo tu (vedi i [termini](../terminos/#compartidas)).

## 5. Provalo {#probar}

In «Prova il tuo font» scrivi qualsiasi testo e confronta il tuo font con quelli della community e con font liberi. Puoi anche caricare un font dal tuo computer con «Carica un font (.ttf, .otf, .woff)».

## 6. Regolalo nell'editor {#editor}

«Regola il tuo font» (sperimentale) modifica un font generato in questo browser, uno di «I miei font» o uno che carichi dal tuo computer. L'anteprima si aggiorna a ogni regolazione; altrimenti premi «Aggiorna anteprima». Le opzioni sono in sezioni espandibili:

- **Spaziatura** e **Crenatura**: lo spazio tra le lettere e la regolazione di coppie specifiche (AV, To…). «Crenatura automatica» lo calcola da solo.
- **Effetti di stile**: spessore, larghezza, inclinazione, smussatura, effetto schizzo, contorno e griglia per tutto il font.
- **Correggi una lettera**: alza, abbassa, ridimensiona o ritocca a mano una singola lettera.
- **Legature**: lettere unite con un disegno proprio (fi, th…), con il loro modello. Senza disegnare nulla, in **Legature senza modello** unisci due lettere regolandone distanza e altezza.
- **Corsivo legato** e **Varianti delle lettere**: con i loro modelli, minuscole che si collegano tra loro e versioni alternative di ogni lettera che si alternano mentre scrivi, per un aspetto più naturale.
- **Versioni**: salva le regolazioni con un nome per tornarci in seguito.

«Salva le modifiche» applica le regolazioni al tuo font (si parte sempre dal disegno originale, quindi non si perde nulla). «Salva come nuovo font» crea un altro font in «I miei font» e lascia l'originale com'era. Puoi anche scaricare direttamente il risultato in qualsiasi formato.

## 7. Installalo {#instalar}

- **Windows:** clic destro sul file TTF o OTF → «Installa».
- **macOS:** doppio clic sul file → «Installa» in Libro Font.
- **Linux:** doppio clic e «Installa», oppure copia il file in `~/.local/share/fonts`.
- **Web:** usa il WOFF2 con una regola `@font-face` nel tuo CSS.

Dopo l'installazione, riavvia il programma in cui vuoi usarlo. Su telefoni e tablet, installare font dipende dal sistema e dalle singole app.

## 8. Problemi frequenti {#problemas}

- **Lettere tagliate o macchiate:** il tratto toccava il bordo della casella o la foto aveva ombre. Rifai quella pagina.
- **Lettere di dimensioni diverse:** rispetta le linee guida; nell'editor, «Correggi una lettera» permette di correggere una singola lettera.
- **Manca un carattere:** non era nel modello che hai usato. Scegli un modello più completo.
- **La generazione è lenta o fallisce:** i PDF grandi richiedono più tempo. Se fallisce, prova con PNG o riprova più tardi.

## 9. Aiuto {#ayuda}

Dubbi, errori o idee? Apri una segnalazione nel [repository di OwnFonts](https://github.com/c4p0/OwnFonts/issues). È pubblica: non scriverci la tua email né altri dati personali. Condizioni d'uso e privacy sono nei [termini e condizioni](../terminos/).

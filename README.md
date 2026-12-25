# NetSkyDiver Sfondi

Sfondi che cambiano a rotazione, con un calendario italiano (data, settimana, festività) che si aggiorna da solo.

![Esempio](screenshots/esempio.jpg)

## Si adatta allo schermo

A ogni cambio legge i monitor e compone l'immagine su misura:

| Schermo | Risultato |
| --- | --- |
| Più monitor affiancati (molto largo) | un panorama steso su tutti |
| Un monitor | ritaglio centrale, calendario sempre visibile |
| Verticale, o più largo del panorama | immagine intera con bordi sfocati |

## Installazione

```bash
git clone https://github.com/INetSkyDiverI/netskydiver-sfondi.git
cd netskydiver-sfondi
./install.sh
```

Per rimuoverlo: `./uninstall.sh`.

## Opzioni

```
--minuti 10            durata di ogni sfondo (predefinito 5)
--cartella ~/Foto      usa le tue immagini
--modo unito|singolo   forza il panorama unico o la stessa immagine per monitor
--intera               non ritagliare mai
--risoluzione 1920x1080
--desktop xfce|gnome|cinnamon|mate|kde|altro
--una-volta            cambia sfondo ed esce
--prova                crea l'immagine senza impostarla
```

## Stato delle prove

- Composizione dell'immagine provata su Debian 12 a varie risoluzioni.
- Il cambio effettivo dello sfondo (XFCE, GNOME, Cinnamon, MATE, KDE, `feh`): **comandi scritti ma non ancora provati** dal vivo.
- Arch e Slackware: **non ancora provati**.
- Solo Linux. Su Wayland il cambio dipende dal desktop (GNOME, KDE); `feh` richiede X11.
- Su desktop senza avvio automatico (i3, Openbox…) aggiungi `python3 ~/.local/share/netskydiver-sfondi/sfondi.py &` al file di avvio.

## Immagini e licenza

Codice con licenza MIT. Gli sfondi in `originali/` sono disegnati da `genera_sfondi.py`; le decorazioni festive sono illustrazioni generate. Se aggiungi immagini tue, assicurati di avere il diritto di usarle e di non pubblicare materiale protetto di altri.

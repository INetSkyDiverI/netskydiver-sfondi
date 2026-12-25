#!/bin/sh
# Rimuove l'avvio automatico e il programma. Le immagini restano.
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/netskydiver-sfondi"
pkill -u "$(id -u)" -f "$DEST/sfondi.py"
rm -f "${XDG_CONFIG_HOME:-$HOME/.config}/autostart/netskydiver-sfondi.desktop"
rm -f "$DEST/sfondi.py" "$DEST/calendario.py" "$DEST/festivita.png" "$DEST/festivita-speciali.png"
echo "Rimosso. Le tue immagini sono in $DEST/originali"

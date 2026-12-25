#!/bin/sh
# Installa NetSkyDiver Sfondi per l'utente corrente e lo avvia a ogni accesso.
set -e
cd "$(dirname "$0")"
if command -v pacman >/dev/null; then
    sudo pacman -S --needed python python-pillow xorg-xrandr ttf-dejavu feh
elif command -v apt-get >/dev/null; then
    sudo apt-get install -y python3 python3-pil x11-xserver-utils fonts-dejavu-core feh
fi
# Slackware: l'installazione completa ha gia' Python, Pillow, xrandr, DejaVu e feh.
python3 -c 'import PIL' || { echo "Manca Pillow (python-pillow)."; exit 1; }

DEST="${XDG_DATA_HOME:-$HOME/.local/share}/netskydiver-sfondi"
AUTO="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"
mkdir -p "$DEST/originali" "$AUTO"
cp sfondi.py calendario.py festivita.png festivita-speciali.png "$DEST/"
cp -n originali/* "$DEST/originali/" 2>/dev/null || true
cat > "$AUTO/netskydiver-sfondi.desktop" <<FINE
[Desktop Entry]
Type=Application
Name=NetSkyDiver Sfondi
Exec=python3 "$DEST/sfondi.py"
Terminal=false
FINE
echo "Installato in $DEST"
echo "Parte al prossimo accesso. Per avviarlo subito: python3 \"$DEST/sfondi.py\" &"

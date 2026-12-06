#!/bin/sh
# Installs Encryptra for the current user only. No sudo needed.
#   ./install.sh              install or update
#   ./install.sh --uninstall  remove the app (your keys are kept in ~/.local/share/Startbench)
set -eu
umask 022   # installed files are writable by you only, whatever your usual setting

if [ "$(id -u)" = "0" ]; then
    echo "Run this as yourself, without sudo. Encryptra installs for your user only." >&2
    exit 1
fi

here=$(cd "$(dirname "$0")" && pwd)
data="${XDG_DATA_HOME:-$HOME/.local/share}"
dest="$data/encryptra"
desktop="$data/applications/encryptra.desktop"
icon="$data/icons/hicolor/512x512/apps/encryptra.png"
bin="$HOME/.local/bin/encryptra"

if [ "${1:-}" = "--uninstall" ]; then
    rm -rf "$dest" "$desktop" "$icon" "$bin"
    echo "Encryptra removed. Your keys are still in $data/Startbench."
    exit 0
fi

rm -rf "$dest"
mkdir -p "$dest" "$(dirname "$desktop")" "$(dirname "$icon")" "$(dirname "$bin")"
cp -R "$here/Encryptra/." "$dest/"
chmod -R go-w "$dest"
cp "$(find "$dest" -path '*privacy_helper/resources/icon.png' | head -n 1)" "$icon"
ln -sf "$dest/Encryptra" "$bin"

cat > "$desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Encryptra
Comment=Hide personal details before using AI tools
Exec="$dest/Encryptra" %F
Icon=encryptra
Terminal=false
Categories=Office;Utility;
StartupWMClass=Encryptra
EOF

command -v update-desktop-database >/dev/null && update-desktop-database "$data/applications" 2>/dev/null || true
echo "Encryptra is installed. Open it from your applications menu, or run: $bin"

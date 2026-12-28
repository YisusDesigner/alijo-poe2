#!/usr/bin/env bash
# Instalador de Alijo PoE2 para Linux (instalación por usuario, sin sudo).
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PREFIX="${PREFIX:-$HOME/.local}"
BIN_DIR="$PREFIX/bin"
APP_DIR="$PREFIX/share/applications"
ICON_DIR="$PREFIX/share/icons/hicolor/scalable/apps"
DATA_DIR="$PREFIX/share/alijo-poe2"

if [[ "${1:-}" == "--uninstall" ]]; then
    rm -f "$BIN_DIR/alijo-poe2"
    rm -f "$APP_DIR/alijo-poe2.desktop"
    rm -f "$ICON_DIR/alijo-poe2.svg"
    echo "Alijo PoE2 desinstalado (los datos se conservan en $DATA_DIR/alijo.json)."
    exit 0
fi

if ! command -v python3 >/dev/null 2>&1; then
    echo "Error: no se encontró python3. Instala Python 3.10 o posterior." >&2
    exit 1
fi

if ! python3 -c "import PySide6" >/dev/null 2>&1; then
    cat >&2 <<'EOF'
Error: falta la dependencia PySide6.

Instálala con el gestor de paquetes de tu distribución o con pip:
  Arch Linux:        sudo pacman -S python pyside6
  Debian/Ubuntu:     sudo apt install python3 python3-pyside6.qtwidgets
  Fedora:            sudo dnf install python3-pyside6
  Con pip (usuario): python3 -m pip install --user PySide6

Después vuelve a ejecutar ./install.sh
EOF
    exit 1
fi

mkdir -p "$BIN_DIR" "$APP_DIR" "$ICON_DIR" "$DATA_DIR"

cat > "$BIN_DIR/alijo-poe2" <<EOF
#!/bin/sh
exec python3 "$REPO_DIR/main.py" "\$@"
EOF
chmod +x "$BIN_DIR/alijo-poe2"

install -m 644 "$REPO_DIR/assets/alijo-poe2.svg" "$ICON_DIR/alijo-poe2.svg"

cat > "$APP_DIR/alijo-poe2.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Alijo PoE2
Comment=Alijo local de Path of Exile 2 (captura objetos con Ctrl+C)
Exec=$BIN_DIR/alijo-poe2 gui
Icon=alijo-poe2
Terminal=false
Categories=Game;
StartupWMClass=alijo-poe2
EOF
chmod 644 "$APP_DIR/alijo-poe2.desktop"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APP_DIR" >/dev/null 2>&1 || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -f "$PREFIX/share/icons/hicolor" >/dev/null 2>&1 || true
fi

echo "Alijo PoE2 instalado correctamente."
echo "  Lanzador:  $BIN_DIR/alijo-poe2  (o «Alijo PoE2» en el menú de aplicaciones)"
echo "  Código:    $REPO_DIR  (si se mueve la carpeta, vuelve a ejecutar ./install.sh)"
echo "  Datos:     $DATA_DIR/alijo.json"
echo
echo "Para abrir la aplicación:  alijo-poe2 gui"

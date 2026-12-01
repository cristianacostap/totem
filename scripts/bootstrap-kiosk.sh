#!/usr/bin/env bash
# bootstrap del stack mínimo del tótem sobre Debian 13 netinst.
# Idempotente: se puede correr dos veces sin romper nada.
# Uso: sudo ./scripts/bootstrap-kiosk.sh
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive

echo "== paquetes base =="
apt-get update -qq
apt-get install -y --no-install-recommends \
  curl ca-certificates jq unzip \
  xserver-xorg xserver-xorg-legacy xinit \
  openbox x11-xserver-utils \
  chromium \
  fonts-dejavu fonts-liberation \
  python3-venv python3-pip \
  pipewire pipewire-pulse wireplumber \
  alsa-utils

echo "== Xorg: permitir arranque sin root desde consola =="
cat > /etc/X11/Xwrapper.config <<'EOF'
allowed_users=anybody
needs_root_rights=yes
EOF

echo "== verificación =="
for bin in chromium Xorg openbox python3; do
  printf '%-12s %s\n' "$bin" "$(command -v "$bin" || echo FALTA)"
done
echo
echo "RAM después de instalar (sin X corriendo):"
free -m | awk 'NR<=2'

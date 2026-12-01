#!/bin/sh
# Migra una interfaz ifupdown con wpa-ssid/wpa-psk a un wpa_supplicant.conf
# persistente con update_config=1, para que el tótem pueda gestionar redes.
# Uso: sudo systemd-run --unit=totem-net-migrate --collect /bin/sh migrate-wifi-conf.sh [iface]
# Deja backup de /etc/network/interfaces y revierte solo si no recupera IP + ruta.
set -u
IFACE=${1:-wlp1s0}
CONF=/etc/wpa_supplicant/wpa_supplicant.conf
IFACES=/etc/network/interfaces
TS=$(date +%Y%m%d-%H%M%S)
BAK="$IFACES.bak-$TS"
LOG=/var/log/totem-net-migrate.log

exec >>"$LOG" 2>&1
echo "[$(date -Is)] migrando $IFACE"
[ "$(id -u)" = "0" ] || { echo "no soy root"; exit 1; }

cp -a "$IFACES" "$BAK" || exit 1

python3 - "$IFACES" "$CONF" "$IFACE" <<'PY'
import re
import subprocess
import sys

ifaces, conf, iface = sys.argv[1:4]
lines = open(ifaces, encoding="utf-8").read().splitlines()


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


ssid = psk = None
for line in lines:
    m = re.match(r"\s*wpa-ssid\s+(.+)$", line)
    if m:
        ssid = unquote(m.group(1))
    m = re.match(r"\s*wpa-psk\s+(.+)$", line)
    if m:
        psk = unquote(m.group(1))
if not ssid or not psk:
    print("faltan wpa-ssid/wpa-psk en interfaces")
    sys.exit(2)

psk = psk.strip()
if re.fullmatch(r"[0-9a-fA-F]{64}", psk):
    psk_line = f"    psk={psk}"
else:
    out = subprocess.run(["/usr/bin/wpa_passphrase", ssid, psk],
                         capture_output=True, text=True, check=True).stdout
    m = re.search(r"^\s*psk=([0-9a-fA-F]{64})$", out, re.M)
    if not m:
        print("wpa_passphrase no devolvió un hash")
        sys.exit(3)
    psk_line = f"    psk={m.group(1)}"

safe_ssid = ssid.replace("\\", "\\\\").replace('"', '\\"')
conf_text = (
    "ctrl_interface=DIR=/run/wpa_supplicant GROUP=netdev\n"
    "update_config=1\n"
    "country=UY\n\n"
    "network={\n"
    f'    ssid="{safe_ssid}"\n'
    f"{psk_line}\n"
    "    key_mgmt=WPA-PSK\n"
    "}\n"
)
open(conf, "w", encoding="utf-8").write(conf_text)

out: list[str] = []
inserted = False
for line in lines:
    if re.match(r"\s*wpa-ssid\s", line) or re.match(r"\s*wpa-psk\s", line):
        continue
    out.append(line)
    if re.match(rf"\s*iface\s+{re.escape(iface)}\s+inet\s+", line) and not inserted:
        out.append(f"\twpa-conf {conf}")
        inserted = True
if not inserted:
    print("no encontré el bloque iface")
    sys.exit(4)
open(ifaces, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"config escrita para {ssid}")
PY

RC=$?
if [ "$RC" -ne 0 ]; then
    echo "falló la generación (rc=$RC); no toco la red"
    exit 1
fi
chmod 600 "$CONF"
chown root:root "$CONF"

echo "reiniciando networking"
sleep 2
systemctl restart networking

OK=0
i=0
while [ "$i" -lt 30 ]; do
    i=$((i + 1))
    sleep 1
    if ip -4 addr show "$IFACE" 2>/dev/null | grep -q "inet " &&
       ip route 2>/dev/null | grep -q "default .* dev $IFACE"; then
        OK=1
        break
    fi
done

if [ "$OK" = "1" ]; then
    chmod 600 "$CONF"
    echo "[$(date -Is)] migración OK; red arriba en ${i}s"
    exit 0
fi

echo "[$(date -Is)] sin IP/ruta tras 30s: revierto $IFACES"
cp -a "$BAK" "$IFACES"
systemctl restart networking
exit 1

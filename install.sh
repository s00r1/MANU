#!/bin/bash
set -Eeuo pipefail
cd "$(dirname "$0")"
[[ $(id -u) == 0 ]] || { echo 'Lancer avec sudo bash install.sh'; exit 1; }
[[ -f /etc/armbian-release && -f /boot/armbianEnv.txt ]] || { echo 'MANU cible Armbian minimal sur NanoPi NEO/NEO2.'; exit 1; }
[[ -f manu/main.py && -f manu.service && -f manu/memory.py && -f manu/reliability.py ]] || { echo 'Sources MANU incomplètes.'; exit 1; }
case "$(uname -m)" in armv7l|aarch64) ;; *) echo 'Attention : architecture non testée pour NanoPi.';; esac
export DEBIAN_FRONTEND=noninteractive
trap 'echo "Installation interrompue (ligne $LINENO). Relancer après correction." >&2' ERR
apt-get update
apt-get install -y --no-install-recommends python3 python3-venv python3-pil python3-dev python3-smbus python3-libgpiod gpiod alsa-utils i2c-tools hostapd dnsmasq-base network-manager iproute2 iw rfkill build-essential libjpeg-dev zlib1g-dev libffi-dev curl ca-certificates unzip mpv espeak-ng tzdata
if ! systemctl cat systemd-timesyncd.service >/dev/null 2>&1 && ! systemctl cat chrony.service >/dev/null 2>&1; then
  apt-get install -y --no-install-recommends systemd-timesyncd
fi
if systemctl cat manu.service >/dev/null 2>&1; then systemctl stop manu.service; fi
# Keep a private local backup; it contains the existing Wi-Fi and Gemini settings.
if [[ -d /var/lib/manu && -f /var/lib/manu/settings.json ]]; then
  install -d -m 700 /var/backups/manu
  backup="/var/backups/manu/avant-$(date +%Y%m%d-%H%M%S).tar.gz"
  (umask 077; tar -czf "$backup" -C /var/lib/manu --exclude=models --exclude=music .) || { echo 'Sauvegarde impossible ; installation arrêtée.'; exit 1; }
fi
install -d -m 755 /opt/manu
install -d -m 700 /var/lib/manu /var/lib/manu/models /var/lib/manu/music
python3 -m venv --system-site-packages /opt/manu/venv
/opt/manu/venv/bin/pip install luma.oled 'vosk==0.3.45' 'websockets>=10.4,<16'
/opt/manu/venv/bin/python -c 'import vosk, websockets, luma.oled, gpiod'
/opt/manu/venv/bin/python -m compileall -q manu
for model in vosk-model-small-fr-0.22 vosk-model-spk-0.4; do
  if [[ ! -f "/var/lib/manu/models/$model/.manu-installed" ]]; then
    tmp=$(mktemp -d)
    curl --fail --location --retry 3 --connect-timeout 20 --max-time 600 "https://alphacephei.com/vosk/models/$model.zip" -o "$tmp/model.zip"
    unzip -tq "$tmp/model.zip"
    unzip -q "$tmp/model.zip" -d "$tmp"
    test -d "$tmp/$model"
    rm -rf "/var/lib/manu/models/$model"
    mv "$tmp/$model" /var/lib/manu/models/
    touch "/var/lib/manu/models/$model/.manu-installed"
    rm -rf "$tmp"
  fi
done
# Copy the new program only once dependencies and models have been installed.
cp -r manu /opt/manu/
# Activer l'overlay I2C0 sans effacer les autres overlays Armbian.
cp -an /boot/armbianEnv.txt /boot/armbianEnv.txt.manu-backup
python3 - <<'PY'
from pathlib import Path
p=Path('/boot/armbianEnv.txt'); lines=p.read_text().splitlines(); found=False
for i,line in enumerate(lines):
    if line.startswith('overlays='):
        opts=line.split('=',1)[1].split()
        if 'i2c0' not in opts: opts.append('i2c0')
        lines[i]='overlays='+' '.join(opts); found=True; break
if not found:lines.append('overlays=i2c0')
p.write_text('\n'.join(lines)+'\n')
PY
printf 'i2c-dev\n' >/etc/modules-load.d/manu-i2c.conf
modprobe i2c-dev || true
# Eviter un double contrôle de l'écran et des touches sur une image déjà équipée.
for service in nanohat-oled.service nanohatoled.service NanoHatOLED.service; do
  if systemctl cat "$service" >/dev/null 2>&1; then systemctl disable --now "$service"; fi
done
systemctl enable --now NetworkManager.service
rfkill unblock wifi || true
# Choisir le premier dongle détecté uniquement à la première installation.
if [[ ! -f /var/lib/manu/settings.json ]]; then
  WIFI=$(iw dev | awk '$1=="Interface" {print $2; exit}')
  cd /opt/manu
  /opt/manu/venv/bin/python - "${WIFI:-wlan0}" <<'PY'
import sys
from manu.core import Store
s=Store('/var/lib/manu');s.config['interface']=sys.argv[1];s.save()
PY
  cd - >/dev/null
fi
install -m 644 manu.service /etc/systemd/system/manu.service
systemctl daemon-reload
systemctl enable manu.service
# NTP quand disponible ; les réglages manuels sont préservés lors d’une mise à jour.
if ! grep -q '"clock_mode": "manual"' /var/lib/manu/settings.json; then timedatectl set-ntp true || true; fi
printf '\nInstallation MANU terminée. Connecter micro, haut-parleur et dongle compatible AP.\n'
if [[ ! -e /dev/i2c-0 ]]; then
  printf 'Redémarrage nécessaire pour activer I2C0. MANU démarrera seul.\n'
  if [[ ${MANU_NO_REBOOT:-0} != 1 ]]; then systemctl reboot; fi
else
  systemctl restart manu.service
fi
printf 'Après démarrage : K1, Wi-Fi MANU-SETUP, code OLED, puis K2.\n'

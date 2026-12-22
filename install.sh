#!/bin/bash
set -Eeuo pipefail
cd "$(dirname "$0")"
[[ $(id -u) == 0 ]] || { echo 'Lancer avec sudo bash install.sh'; exit 1; }
[[ -f /etc/armbian-release && -f /boot/armbianEnv.txt ]] || { echo 'MANU cible Armbian Debian 13 minimal sur NanoPi NEO H3.'; exit 1; }
[[ -f scripts/vosk_arm.py && -f manu/main.py && -f manu.service && -f manu/memory.py && -f manu/reliability.py ]] || { echo 'Sources MANU incomplètes.'; exit 1; }
[[ $(uname -m) == armv7l ]] || { echo 'NanoPi NEO H3 32 bits (armv7l) requis.'; exit 1; }
BOARD_MODEL=$(tr -d '\000' </proc/device-tree/model)
[[ "$BOARD_MODEL" == *"NanoPi NEO"* && "$BOARD_MODEL" != *"NEO2"* && "$BOARD_MODEL" != *"NEO Air"* && "$BOARD_MODEL" != *"NEO Core"* && "$BOARD_MODEL" != *"NEO Plus"* && "$BOARD_MODEL" != *"NEO3"* && "$BOARD_MODEL" != *"NEO4"* ]] || { echo "Carte non ciblée : $BOARD_MODEL"; exit 1; }
grep -Eq '^VERSION_ID="?13"?$' /etc/os-release || { echo 'Debian 13 requis.'; exit 1; }
grep -q '^overlay_prefix=sun8i-h3$' /boot/armbianEnv.txt || { echo 'Vérifier le préfixe des overlays H3 dans armbianEnv.txt.'; }
[[ -f /boot/dtb/overlay/sun8i-h3-i2c0.dtbo ]] || { echo 'Overlay I2C0 H3 non trouvé au chemin habituel.'; }
export DEBIAN_FRONTEND=noninteractive
trap 'echo "Installation interrompue (ligne $LINENO). Relancer après correction." >&2' ERR
apt-get update
apt-get install -y --no-install-recommends python3 python3-venv python3-pil python3-cffi python3-cbor2 python3-dev python3-smbus python3-libgpiod gpiod alsa-utils i2c-tools hostapd dnsmasq-base network-manager wpasupplicant iproute2 iw rfkill build-essential libjpeg-dev zlib1g-dev libffi-dev curl ca-certificates unzip mpv libsonic0 libspeexdsp1 libwebrtc-audio-processing-1-3 tzdata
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
/opt/manu/venv/bin/pip install --upgrade yt-dlp
/opt/manu/venv/bin/pip install luma.oled 'qrcode>=7.4,<9' 'vosk==0.3.45' 'websockets>=10.4,<16'
# Debian 13 refuses the executable stack requested by the ARMv7 wheel.
python3 scripts/vosk_arm.py /opt/manu/venv/lib/python*/site-packages/vosk/libvosk.so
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
install -m 644 scripts/bootcheck.py /opt/manu/bootcheck.py
(cd /opt/manu && venv/bin/python -B -c 'import manu.main')
python3 /opt/manu/bootcheck.py --snapshot
sync
# Activer I2C0 et le codec analogique H3 pour le jack du NanoHat.
OLD_ENV_HASH=$(sha256sum /boot/armbianEnv.txt | cut -d' ' -f1)
cp -an /boot/armbianEnv.txt /boot/armbianEnv.txt.manu-backup
python3 - <<'PY'
from pathlib import Path
p=Path('/boot/armbianEnv.txt'); lines=p.read_text().splitlines(); found=False
wanted=['i2c0']
if any(Path('/boot/dtb').rglob('sun8i-h3-analog-codec.dtbo')):wanted.append('analog-codec')
else:print('Codec analogique : overlay non trouvé, vérifier aplay -l après redémarrage.')
for i,line in enumerate(lines):
    if line.startswith('overlays='):
        opts=line.split('=',1)[1].split()
        for overlay in wanted:
            if overlay not in opts:opts.append(overlay)
        lines[i]='overlays='+' '.join(opts); found=True; break
if not found:lines.append('overlays='+' '.join(wanted))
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
sync
# NTP quand disponible ; les réglages manuels sont préservés lors d’une mise à jour.
if ! grep -q '"clock_mode": "manual"' /var/lib/manu/settings.json; then timedatectl set-ntp true || true; fi
printf '\nInstallation MANU terminée. Connecter micro, haut-parleur et dongle compatible AP.\n'
if [[ ! -e /dev/i2c-0 || "$OLD_ENV_HASH" != "$(sha256sum /boot/armbianEnv.txt | cut -d' ' -f1)" ]]; then
  printf 'Redémarrage nécessaire pour activer I2C0 et le codec audio. MANU démarrera seul.\n'
  if [[ ${MANU_NO_REBOOT:-0} != 1 ]]; then systemctl reboot; fi
else
  systemctl restart manu.service
fi
printf 'Après démarrage : K1, Wi-Fi MANU-SETUP, réglages directs sur http://192.168.77.1, puis K2.\n'
